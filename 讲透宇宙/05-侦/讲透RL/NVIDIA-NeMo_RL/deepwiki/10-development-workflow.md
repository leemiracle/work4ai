<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 10 Development Workflow · fetched 2026-11-13 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/_build_container.yml](.github/workflows/_build_container.yml)
- [.github/workflows/_pr_comment.yml](.github/workflows/_pr_comment.yml)
- [.github/workflows/_submodule_check.yml](.github/workflows/_submodule_check.yml)
- [.github/workflows/cicd-approve-test-queue.yml](.github/workflows/cicd-approve-test-queue.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [.github/workflows/close-inactive-issue-pr.yml](.github/workflows/close-inactive-issue-pr.yml)
- [.github/workflows/community-bot.yml](.github/workflows/community-bot.yml)
- [.github/workflows/detect-secrets.yml](.github/workflows/detect-secrets.yml)
- [.github/workflows/release-docs.yml](.github/workflows/release-docs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile](docker/Dockerfile)
- [examples/nemo_gym/prefetch_omni_envs.yaml](examples/nemo_gym/prefetch_omni_envs.yaml)
- [nemo_rl/package_info.py](nemo_rl/package_info.py)
- [pyproject.toml](pyproject.toml)
- [pyrefly.toml](pyrefly.toml)
- [tests/functional/grpo_async_gym.sh](tests/functional/grpo_async_gym.sh)
- [tests/unit/L0_Unit_Tests_Other.sh](tests/unit/L0_Unit_Tests_Other.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page guides developers through contributing to NeMo RL, including setting up a development environment, understanding the testing strategy, navigating the CI/CD pipeline, and building containers. For information about deploying on clusters, see [Cluster Deployment](#9). For interactive debugging workflows, see [Interactive Development and Debugging](#9.3).

---

## Development Environment Setup

### UV Package Manager

NeMo RL uses **UV** (version 0.11.28+) as its primary package manager for fast, reproducible dependency resolution. The project is defined in `pyproject.toml` [pyproject.toml:1-109](). UV manages both core dependencies and optional extras for different backends like `fsdp`, `automodel`, and `vllm` [pyproject.toml:111-125]().

**Installation workflow**:

```mermaid
graph TB
    subgraph "Initial Setup"
        CLONE["Clone Repository<br/>git clone + submodules"]
        UVINSTALL["Install UV<br/>curl astral.sh/uv/0.11.28/install.sh"]
        PYVERSION["Install Python 3.13.14<br/>uv python install 3.13.14"]
    end
    
    subgraph "Dependency Management"
        VENV["Create Virtual Environment<br/>uv venv"]
        SYNC["Install Dependencies<br/>uv sync"]
        EXTRAS["Optional Extras<br/>--extra vllm/sglang/mcore/automodel"]
    end
    
    subgraph "Build System"
        LOCKFILE["uv.lock<br/>Locked dependency versions"]
        WORKSPACE["UV Workspace<br/>nemo-gym, nemo-rl, template-project"]
    end
    
    CLONE --> UVINSTALL
    UVINSTALL --> PYVERSION
    PYVERSION --> VENV
    VENV --> SYNC
    SYNC --> EXTRAS
    
    LOCKFILE --> SYNC
    WORKSPACE --> SYNC
```

**Sources**: [pyproject.toml:1-125](), [uv.lock:1-70](), [docker/Dockerfile:108-113]()

### Submodule Management

NeMo RL integrates external dependencies as git submodules in the `3rdparty/` directory to facilitate workspace-wide dependency resolution. These are managed as members of the UV workspace [uv.lock:65-70]().

| Submodule | Path | Purpose |
|-----------|------|---------|
| **Megatron-Bridge** | `3rdparty/Megatron-Bridge-workspace/Megatron-Bridge` | Checkpoint conversion between HF and Megatron |
| **Automodel** | `3rdparty/Automodel-workspace/Automodel` | Custom model implementations with optimizations |
| **NeMo Gym** | `3rdparty/Gym-workspace/Gym` | Multi-turn RL environments and evaluators [tests/functional/grpo_async_gym.sh:29-30]() |

**Sources**: [uv.lock:65-70](), [tests/functional/grpo_async_gym.sh:29-30]()

---

## Testing Strategy

### Test Level Hierarchy

NeMo RL uses a **four-tier testing strategy** optimized for cost and coverage:

```mermaid
graph LR
    subgraph "Test Levels"
        L0["L0: Unit/Docs/Lint<br/>No GPU required"]
        L1["L1: Functional<br/>L0 + Recipe validation"]
        L2["L2: Convergence<br/>L1 + Full training runs"]
        LFAST["Lfast: Quick Subset<br/>Reuses main container"]
    end
    
    subgraph "Execution Context"
        PR["Pull Request"]
        MERGE["Merge Group"]
        NIGHTLY["Nightly Schedule"]
        DISPATCH["Workflow Dispatch"]
    end
    
    PR -->|Labels| L0
    PR -->|Labels| LFAST
    MERGE --> L1
    NIGHTLY --> L1
    DISPATCH --> L2
```

The pre-flight job in `.github/workflows/cicd-main.yml` determines the test level based on labels like `CI:L0`, `CI:L1`, or `CI:Lfast` [.github/workflows/cicd-main.yml:139-165]().

**Sources**: [.github/workflows/cicd-main.yml:24-35](), [.github/workflows/cicd-main.yml:139-165]()

### Functional Test Execution

Functional tests validate algorithm implementations (GRPO, SFT, DPO) by running small-scale training jobs and checking metrics against thresholds. For example, the `grpo_async_gym.sh` test validates `gen_kl_error` and `validation/accuracy` [tests/functional/grpo_async_gym.sh:98-100]().

| Algorithm | Test Script | Key Metrics Checked |
|-----------|-------------|---------------------|
| **GRPO (Async)** | `tests/functional/grpo_async_gym.sh` | `gen_kl_error`, `validation/accuracy` [tests/functional/grpo_async_gym.sh:98-100]() |
| **Unit Tests** | `tests/unit/L0_Unit_Tests_Other.sh` | Sharded coverage of algorithms, data, and distributed utils [tests/unit/L0_Unit_Tests_Other.sh:22-30]() |

Tests are executed within the container using `uv run coverage run` to track code coverage [tests/functional/grpo_async_gym.sh:55-56]().

**Sources**: [tests/functional/grpo_async_gym.sh:55-100](), [tests/unit/L0_Unit_Tests_Other.sh:22-30]()

---

## CI/CD Pipeline

The CI/CD pipeline is managed via GitHub Actions. It includes quality gates for:
* **DCO Checks**: Ensuring all commits are signed-off.
* **Linting**: Pyrefly static analysis configured via `pyrefly.toml` [pyrefly.toml:1-23]().
* **Container Builds**: Building fresh images for L0/L1/L2 tests unless `image_tag` is overridden [.github/workflows/cicd-main.yml:36-39]().

The pipeline uses a `Test Template` action to standardize docker execution across different runners, mounting test data and handling `uv` virtual environment prefetching at startup [.github/actions/test-template/action.yml:132-138]().

**Sources**: [.github/workflows/cicd-main.yml:14-173](), [.github/actions/test-template/action.yml:132-138](), [pyrefly.toml:1-23]()

---

## Docker and Containerization

### Multi-Stage Build Architecture

The NeMo RL container uses a **hermetic multi-stage build** for reproducibility:

```mermaid
graph TB
    subgraph "Build Stages"
        BASE["Base Stage<br/>CUDA-DL-Base 26.05<br/>UV + Python 3.13.14"]
        HERMETIC["Hermetic Stage<br/>Dependency Sync<br/>Custom vLLM Build"]
        RELEASE["Release Stage<br/>Source Code<br/>Venv Prefetching"]
    end
    
    BASE --> HERMETIC
    HERMETIC --> RELEASE
```

**Key Container Features**:
* **Base Image**: Uses `nvcr.io/nvidia/cuda-dl-base:26.05-cuda13.2-devel-ubuntu24.04` [docker/Dockerfile:26]().
* **UV Integration**: Installs UV version 0.11.28 and pre-compiles heavy dependencies like `transformer-engine` and `flash-attn` [docker/Dockerfile:108-113]().
* **Venv Prefetching**: Pre-creates virtual environments for Ray workers to prevent runtime compilation overhead, stored in `/opt/ray_venvs` [docker/Dockerfile:122]().
* **Fingerprinting**: Generates a container fingerprint to detect environment drifts [.github/actions/test-template/action.yml:137]().

**Sources**: [docker/Dockerfile:26-123](), [.github/actions/test-template/action.yml:132-138]()

---

## Development Environment Setup Details

For detailed setup instructions, including pre-commit hooks and code style conventions, see the following child pages:

*   [CI/CD Pipeline](#10.1) — Detailed GitHub Actions workflow and quality gates.
*   [Testing Strategy](#10.2) — Test levels, recipe validation, and GPU budgets.
*   [Docker and Containerization](#10.3) — Dockerfile structure and multi-stage build details.
*   [Development Environment](#10.4) — Local setup with UV, submodules, and pre-commit hooks.

---

