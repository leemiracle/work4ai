<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 13 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/common/long-doc-qa-l2.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/common/long-doc-qa-l2.sh)
- [.github/scripts/build_rocm_wheel.sh](.github/scripts/build_rocm_wheel.sh)
- [.github/workflows/build_rocm_artifacts.yml](.github/workflows/build_rocm_artifacts.yml)
- [.github/workflows/nightly_build.yml](.github/workflows/nightly_build.yml)
- [.github/workflows/pr_full_build.yml](.github/workflows/pr_full_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.standalone](docker/Dockerfile.standalone)
- [docker/README.md](docker/README.md)
- [docs/design/v1/distributed/storage_controllers/prefetch_controller.md](docs/design/v1/distributed/storage_controllers/prefetch_controller.md)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/mp/l2_storage/index.rst](docs/source/mp/l2_storage/index.rst)
- [docs/source/mp/operator.rst](docs/source/mp/operator.rst)
- [lmcache/v1/distributed/storage_controllers/prefetch_policy.py](lmcache/v1/distributed/storage_controllers/prefetch_policy.py)
- [operator/api/v1alpha1/lmcacheengine_types.go](operator/api/v1alpha1/lmcacheengine_types.go)
- [operator/config/crd/bases/lmcache.lmcache.ai_cacheblendengines.yaml](operator/config/crd/bases/lmcache.lmcache.ai_cacheblendengines.yaml)
- [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml](operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml)

</details>



This page provides a high-level overview of deployment options for LMCache, covering containerized environments, Kubernetes orchestration, and production deployment patterns [docs/source/mp/deployment.rst:1-194](), [docker/README.md:1-224](). It serves as a parent guide linking to dedicated child pages for deep technical details.

For details, see [Docker Images](#13.1), [Kubernetes Operator](#13.2), and [Production Deployment Patterns](#13.3).

Sources: [docs/source/mp/deployment.rst:1-194](), [docker/README.md:1-224]()

---

## 13.1 Docker Images

Containerized deployments package LMCache for integration with vLLM OpenAI servers, standalone multiprocessing servers, and lightweight runtimes [docker/README.md:1-224](). The Dockerfiles support multiple build targets ranging from source-compiled images with NIXL support to lightweight PyPI installations [docker/Dockerfile:1-122](), [docker/Dockerfile.standalone:1-166]().

Essential container configurations involve network and IPC settings, such as `--ipc host` or utilizing isolated IPC configurations for environments lacking shared `/dev/shm` access [docs/source/mp/deployment.rst:37-107](). The `--isolated-ipc` flag configures IPC mechanisms to work in containers that do not share host IPC namespaces [docs/source/mp/deployment.rst:74-97]().

For details, see [Docker Images](#13.1).

Title: "Docker Build Stage Mapping"
```mermaid
graph TD
    BaseStage["base [docker/Dockerfile:17]"] --> ImageBuild["image-build [docker/Dockerfile:56]"]
    BaseStage --> ImageRelease["image-release [docker/Dockerfile:133]"]
    ImageBuild --> WheelInstall["uv_pip_install [docker/Dockerfile:117]"]
    StandAloneBase["base [docker/Dockerfile.standalone:14]"] --> LmCacheBuild["lmcache-build [docker/Dockerfile.standalone:100]"]
    LmCacheBuild --> LmCacheFinal["lmcache-final [docker/Dockerfile.standalone:142]"]

    style BaseStage fill:#fff,stroke:#333,stroke-width:2px;
    style ImageBuild fill:#fff,stroke:#333,stroke-width:2px;
    style ImageRelease fill:#fff,stroke:#333,stroke-width:2px;
    style WheelInstall fill:#fff,stroke:#333,stroke-width:2px;
    style StandAloneBase fill:#fff,stroke:#333,stroke-width:2px;
    style LmCacheBuild fill:#fff,stroke:#333,stroke-width:2px;
    style LmCacheFinal fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [docker/Dockerfile:17-133](), [docker/Dockerfile.standalone:14-142](), [docker/README.md:1-202](), [docs/source/mp/deployment.rst:11-113]()

---

## 13.2 Kubernetes Operator

For large-scale container orchestrations, LMCache provides a Kubernetes Operator (`operator/`) that automates lifecycle management through Custom Resource Definitions (CRDs) such as `LMCacheEngine` and `CacheBlendEngine` [docs/source/mp/deployment.rst:121-194](), [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml:1-37](). The operator reconciles declarative configurations into underlying Kubernetes resources like DaemonSets, Deployments, Services, and ConfigMaps using builder modules [docs/source/mp/deployment.rst:121-194](), [examples/multi_process/lmcache-daemonset.yaml:1-55]().

The operator architecture ensures proper host IPC mapping for CUDA IPC zero-copy memory transfers and coordinates multi-instance discovery [docs/source/mp/deployment.rst:121-194](), [docs/source/mp/operator.rst:1-161]().

For details, see [Kubernetes Operator](#13.2).

Sources: [docs/source/mp/deployment.rst:121-194](), [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml:1-37](), [docs/source/mp/operator.rst:1-161](), [examples/multi_process/lmcache-daemonset.yaml:1-55]()

---

## 13.3 Production Deployment Patterns

Production environments require robust strategies for multi-instance coordination, storage tier selection, health monitoring, and performance tuning [docs/source/mp/index.rst:11-37](), [docs/source/mp/deployment.rst:1-107](). Best practices include running LMCache in multiprocess (MP) mode to decouple cache management from inference engines, configuring affinity pools, and establishing NIXL-based transfer channels [docs/source/mp/index.rst:11-37]().

The L1 memory manager can be configured to use Device-DAX (Direct Access) memory for improved performance, managed by `DevDaxL1MemoryManager` and `DevDaxMemoryAllocator` [lmcache/v1/distributed/memory_manager/devdax_l1_memory_manager.py:23-40](), [lmcache/v1/memory_allocators/devdax_memory_allocator.py:104-187]().

For details, see [Production Deployment Patterns](#13.3).

Title: "Production Storage and Memory Management Architecture"
```mermaid
graph TD
    StorageManager["StorageManager [lmcache.v1.distributed.storage_manager]"] --> DevDaxL1Manager["DevDaxL1MemoryManager [lmcache/v1/distributed/memory_manager/devdax_l1_memory_manager.py:23-40]"]
    DevDaxL1Manager --> DevDaxAllocator["DevDaxMemoryAllocator [lmcache/v1/memory_allocators/devdax_memory_allocator.py:104-187]"]
    DevDaxAllocator --> DevDaxArena["_DevDaxArena [lmcache/v1/memory_allocators/devdax_memory_allocator.py]"]

    style StorageManager fill:#fff,stroke:#333,stroke-width:2px;
    style DevDaxL1Manager fill:#fff,stroke:#333,stroke-width:2px;
    style DevDaxAllocator fill:#fff,stroke:#333,stroke-width:2px;
    style DevDaxArena fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [docs/source/mp/index.rst:11-104](), [docs/source/mp/deployment.rst:1-194](), [lmcache/v1/distributed/memory_manager/devdax_l1_memory_manager.py:23-40](), [lmcache/v1/memory_allocators/devdax_memory_allocator.py:104-187]()

---

