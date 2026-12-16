<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 8 Package Distribution and Docker · fetched 2026-11-13 -->

# Package Distribution and Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/build-test-publish-wheel.yml](Megatron-LM/.github/workflows/build-test-publish-wheel.yml)
- [Megatron-LM/docker/Dockerfile.ci.dev](Megatron-LM/docker/Dockerfile.ci.dev)

</details>



This page provides an overview of the infrastructure used to build, containerize, and distribute the core components of the OpenClaw-RL repository, specifically focusing on the `megatron-core` package and the Docker environments required for training and development.

The distribution system ensures that high-performance training utilities are available as portable Python wheels, while the Docker infrastructure provides reproducible environments containing complex dependencies like NVIDIA NCCL, Transformer Engine, and specialized kernels.

---

## Wheel Build and Publish Pipeline

The repository maintains an automated pipeline for building and publishing Python wheels for `megatron-core` and `megatron-fsdp`. This system uses a two-layer GitHub Actions architecture to handle multi-platform builds (AMD64 and ARM64) and distribution to PyPI or TestPyPI.

**Key Components:**
*   **Caller Workflow**: `build-test-publish-wheel.yml` manages triggers (pushes to `main`, `dev`, or release branches) and security permissions [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:15-33]().
*   **Reusable Template**: The workflow calls `_build_test_publish_wheel.yml` to execute the logic for `manylinux` container execution and `auditwheel` repair [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:40-45]().
*   **Validation**: The `build-test-publish-wheel-summary` job evaluates the results of the build process, checking for failed jobs via the GitHub CLI [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:47-79]().

For detailed technical specifications of the build matrix and publishing logic, see **[Wheel Build and Publish Pipeline](#8.1)**.

**Package Distribution Overview**
```mermaid
graph LR
    subgraph "Build_Phase"
        A["Source_Code"] --> B["manylinux_Docker"]
        B --> C["AMD64_Wheels"]
        B --> D["ARM64_Wheels"]
    end
    subgraph "Verification_Logic"
        C & D --> E["gh_run_view"]
        E --> F["Result_Summary"]
    end
    subgraph "Distribution_Targets"
        F --> G{"Branch_Type"}
        G -- "main" --> H["PyPI"]
        G -- "dev/PR" --> I["TestPyPI"]
    end
```
Sources: [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:1-80]()

---

## Docker Environments

The OpenClaw-RL project relies on specialized Docker images to manage the intricate software stack required for agentic RL and large-scale LLM training. These images serve as the foundation for CI/CD, development, and production training.

**Core Docker Images:**
*   **Development Image (`Dockerfile.ci.dev`)**: A comprehensive environment using `uv` for lightning-fast dependency management. It includes `yq` for YAML processing and pre-configured Python virtual environments [Megatron-LM/docker/Dockerfile.ci.dev:7-24]().
*   **Dependency Management**: The `Dockerfile.ci.dev` uses `uv sync` to install specific groups like `build` and `mlm`, while explicitly excluding heavy packages like `torch` or `nccl` that are expected to be provided by the base NVIDIA PyTorch image [Megatron-LM/docker/Dockerfile.ci.dev:30-52]().
*   **Specialized Patches**: The environment includes specific integrations like the `deepep.patch` for DeepSeek-style MoE communication kernels, ensuring the training stack supports the latest architectural innovations [Megatron-LM/docker/Dockerfile.ci.dev:54-70]().
*   **NVIDIA Internal Tools**: The image includes an optional `jet` stage for NVIDIA-specific benchmarking and logging tools like `jet-api` and `one-logger` [Megatron-LM/docker/Dockerfile.ci.dev:77-94]().

For details on image variants (NeMo, Linting) and the internal install scripts, see **[Docker Environments](#8.2)**.

**Docker Image Composition**
```mermaid
flowchart TD
    Base["FROM_IMAGE_NAME"] --> Dev["Dockerfile.ci.dev"]
    subgraph "Environment_Setup"
        Dev --> UV["uv_0.7.2"]
        Dev --> VENV["UV_PROJECT_ENVIRONMENT_/opt/venv"]
        Dev --> YQ["yq_4.44.1"]
    end
    subgraph "Kernel_Patches"
        Dev --> DEEPEP["DeepEP_hybrid-ep_branch"]
        DEEPEP --> PATCH["deepep.patch"]
    end
    subgraph "External_Dependencies"
        Dev --> JET["jet-api"]
        Dev --> LOG["one-logger"]
    end
```
Sources: [Megatron-LM/docker/Dockerfile.ci.dev:1-96]()

---

## Integration with slime and Megatron-LM

The distribution and containerization systems act as the bridge between the raw code and the execution frameworks:

1.  **slime Framework**: Uses the Docker environments to ensure consistent `Ray` and `SGLang` versions across the training actor and rollout workers.
2.  **Megatron-LM**: The `megatron-core` wheels produced by the pipeline are consumed by other projects in the ecosystem, providing a stable API for model parallelism.
3.  **OpenClaw Methods**: Rely on the `Dockerfile.ci.dev` to provide the necessary `DeepEP` and `NCCL` configurations required for high-throughput training loops.

| System | Primary Distribution Method | Key Container Requirement |
| :--- | :--- | :--- |
| **Megatron-Core** | PyPI Wheels (`.whl`) | `manylinux` compliance [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:42]() |
| **slime** | Docker Image | `uv` virtualenv + `psmisc` [Megatron-LM/docker/Dockerfile.ci.dev:18-20]() |
| **DeepEP** | Source Build (patched) | `NVTE_CUDA_ARCHS` support [Megatron-LM/docker/Dockerfile.ci.dev:32-68]() |

Sources: [Megatron-LM/docker/Dockerfile.ci.dev:16-19](), [Megatron-LM/docker/Dockerfile.ci.dev:32-35](), [Megatron-LM/.github/workflows/build-test-publish-wheel.yml:40-45]()

---

