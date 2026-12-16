<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 9 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [deploy.sh](deploy.sh)
- [docker-bake.hcl](docker-bake.hcl)
- [docker-compose.yaml](docker-compose.yaml)
- [pyproject.toml](pyproject.toml)
- [swarm-config.yaml](swarm-config.yaml)
- [uv.lock](uv.lock)

</details>



This page covers deployment strategies and configuration for Pocket TTS in production environments. It explains containerization options, package distribution mechanisms, and performance optimization via quantization. For development setup information, see [Project Setup](#8.1).

## Overview

Pocket TTS supports multiple deployment approaches to accommodate different use cases, ranging from local ephemeral execution to distributed container clusters managed via Docker Swarm.

| Deployment Method | Use Case | Persistence | Configuration Source |
|------------------|----------|-------------|----------------------|
| **Docker Compose** | Local single-node container deployment | Volume-backed caches | `docker-compose.yaml` [docker-compose.yaml:1-14]() |
| **Docker Swarm** | Production cluster deployment with Traefik routing | Swarm volumes / HF cache | `swarm-config.yaml` [swarm-config.yaml:1-35]() |
| **Package Distribution** | PyPI publication and library integration | Per-project venv | `pyproject.toml` [pyproject.toml:1-24](), `uv.lock` [uv.lock:1-15]() |

The deployment architecture bridges source specifications, packaging rules, and container orchestration.

Diagram: Deployment Architecture

```mermaid
graph TB
    subgraph "Container & Orchestration"
        DF["Dockerfile"]
        DC["docker-compose.yaml"]
        DB["docker-bake.hcl"]
        SC["swarm-config.yaml"]
        DS["deploy.sh"]
    end
    
    subgraph "Distribution & Metadata"
        PT["pyproject.toml"]
        UL["uv.lock"]
    end
    
    subgraph "Runtime Entrypoints"
        CLI["pocket_tts.main:cli_app"]
        SERVE["serve command"]
    end
    
    DF -.->|"Builds image"| CLI
    DC -.->|"Local run"| SERVE
    DB -.->|"Bake targets"| SC
    DS -.->|"Deploy stack"| SC
    PT -.->|"Package definition"| CLI
    UL -.->|"Locked dependencies"| PT
```

Sources: [Dockerfile:1-12](), [docker-compose.yaml:1-14](), [docker-bake.hcl:1-16](), [swarm-config.yaml:1-35](), [deploy.sh:1-7](), [pyproject.toml:1-24](), [uv.lock:1-15]()

---

## Docker Deployment

Pocket TTS provides comprehensive containerization assets including a multi-stage `Dockerfile` [Dockerfile:1-12](), `docker-compose.yaml` [docker-compose.yaml:1-14]() for local testing, `docker-bake.hcl` [docker-bake.hcl:1-16]() for optimized image builds, `swarm-config.yaml` [swarm-config.yaml:1-130]() for production cluster orchestration with Traefik reverse proxy, and a deployment script `deploy.sh` [deploy.sh:1-7]().

For detailed instructions and file breakdowns, see [Docker Deployment](#9.1).

Sources: [Dockerfile:1-12](), [docker-compose.yaml:1-14](), [docker-bake.hcl:1-16](), [swarm-config.yaml:1-130](), [deploy.sh:1-7]()

---

## Package Distribution

Pocket TTS is distributed as a standard Python package using `hatchling` as the build backend [pyproject.toml:72-74](). Dependency resolution and deterministic environment builds are managed via `uv.lock` [uv.lock:1-15]() and `pyproject.toml` [pyproject.toml:1-24](), ensuring that CPU-optimized PyTorch and supporting scientific libraries are correctly installed.

For detailed publishing and installation workflows, see [Package Distribution](#9.2).

Sources: [pyproject.toml:1-103](), [uv.lock:1-15]()

---

## Quantization

To maximize throughput and reduce memory overhead on CPU-constrained production nodes, Pocket TTS supports `int8` quantization. The quantization system leverages backends such as `torchao` [pyproject.toml:28]() or fallbacks to `torch.ao` [pyproject.toml:99-103](), compressing transformer layers with minimal impact on audio synthesis quality.

For benchmarking data and configuration guidelines, see [Quantization](#9.3).

Sources: [pyproject.toml:28](), [pyproject.toml:99-103]()

---

