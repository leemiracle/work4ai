<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 12 Deployment and Infrastructure · fetched 2026-11-26 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/version.txt](docker/version.txt)

</details>



This page documents the deployment environment, containerization, build systems, core patching infrastructure, and hardware integration for the **slime** reinforcement learning framework. slime requires a highly synchronized stack combining SGLang rollout servers and Megatron-LM distributed training actors.

For detailed technical guides on specific subsystems, see the following child pages:
- [Docker Environment](#12.1) — Covers `docker/Dockerfile`, dependency installations, build automation, conda builds, and runtime volume mounts.
- [SGLang Patches](#12.2) — Details SGLang enhancements including disaggregation queues, NSA, weight management APIs, and deterministic quantization kernels.
- [Megatron Patches](#12.3) — Details Megatron modifications for checkpoint loading, INT4 QAT, MTP, rotary embeddings, and hybrid optimizer state backups.
- [Memory Optimization Tools](#12.4) — Explains `deep_ep` buffer patching, `torch_memory_saver` `LD_PRELOAD` hooks, and memory offloading strategies.
- [CI/CD System](#12.5) — Outlines GitHub Actions workflows, test matrix generation, release check scripts, and self-hosted runners.
- [AMD ROCm and NPU Support](#12.6) — Documents AMD ROCm platform containers, patches, compatibility notes, and Ascend NPU integration.

---

## Deployment Architecture and Code Map

The deployment architecture bridges high-throughput LLM rollout inference with distributed tensor-parallel training across multi-node Ray clusters. The build and configuration pipelines are centralized around container definitions (`docker/Dockerfile`) [docker/Dockerfile:1-125]() and version tracking (`docker/version.txt`) [docker/version.txt:1]().

Title: "Deployment Architecture to Code Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space" ["System Deployment Domain"]
        DockerBuild["Container Build Pipeline"]
        VersionTracking["Version Tracking & Releases"]
        OptionalBackends["Optional Hardware Backends"]
    end

    subgraph "Code_Entity_Space" ["Code Modules and Scripts"]
        DockerfileEntity["docker/Dockerfile"]
        VersionFile["docker/version.txt"]
        FlashQlaGuide["docs/en/developer_guide/install_flashqla.md"]
    end

    DockerBuild --> DockerfileEntity
    VersionTracking --> VersionFile
    OptionalBackends --> FlashQlaGuide
```

Sources: [docker/Dockerfile:1-125](), [docker/version.txt:1](), [docs/en/developer_guide/install_flashqla.md:1-44]()

---

## Containerization, Dependencies, and Build Systems

slime provides robust containerized build mechanisms via `docker/Dockerfile` [docker/Dockerfile:1-125]() supporting stable and nightly CUDA builds. The Dockerfile pins exact versions of PyTorch, SGLang, Megatron Core, and performance libraries such as DeepEP and DeepGEMM.

For complete details on container build stages, dependency freezing, and runtime volume configurations, see [Docker Environment](#12.1).

Title: "Container and Environment Build Workflow"
```mermaid
graph LR
    subgraph "Natural_Language_Space" ["Environment Configuration"]
        BaseRuntime["CUDA Runtime & Compat"]
        PinVersions["Component Version Pinning"]
    end

    subgraph "Code_Entity_Space" ["Build Artifacts"]
        DockerBuildFile["docker/Dockerfile"]
        VersionData["docker/version.txt"]
    end

    BaseRuntime --> DockerBuildFile
    PinVersions --> VersionData
```

Sources: [docker/Dockerfile:1-125](), [docker/version.txt:1]()

---

## Core Patching Infrastructure

To achieve strict numerical alignment between SGLang rollouts and Megatron training steps, slime maintains targeted patch stacks applied during container builds. These patches modify residual-add and RMSNorm boundaries, deterministic quantization routines, and distributed checkpoint loaders (`docker/patch/latest/megatron.patch` [docker/patch/latest/megatron.patch:1-47]() and `docker/patch/latest/sglang.patch` [docker/patch/latest/sglang.patch:1-141]()).

For comprehensive details on all version-specific patches, see [SGLang Patches](#12.2) and [Megatron Patches](#12.3).

Sources: [docker/patch/latest/megatron.patch:1-47](), [docker/patch/latest/sglang.patch:1-141]()

---

## Memory Management and Hardware Support

High-performance LLM training under reinforcement learning requires aggressive memory reduction techniques and hardware-specific optimizations. slime integrates custom memory saver hooks, Mooncake transfer engine configurations, and DeepEP buffer allocations to sustain large context lengths and model scales [docker/Dockerfile:1-125](). Optional backends such as FlashQLA for Qwen models are also supported via specialized guides [docs/en/developer_guide/install_flashqla.md:1-44]().

For details on memory saver hooks, see [Memory Optimization Tools](#12.4). For alternative hardware platforms such as AMD ROCm and Ascend NPUs, see [AMD ROCm and NPU Support](#12.6).

Sources: [docker/Dockerfile:1-125](), [docs/en/developer_guide/install_flashqla.md:1-44]()

---

## CI/CD and Release Validation

Releases and nightly builds are governed by automated checks that enforce consistency across Docker build arguments, version records (`docker/version.txt`) [docker/version.txt:1](), and container definitions [docker/Dockerfile:1-125]().

For details on GitHub Actions workflows and validation pipelines, see [CI/CD System](#12.5).

Sources: [docker/version.txt:1](), [docker/Dockerfile:1-125]()

---

