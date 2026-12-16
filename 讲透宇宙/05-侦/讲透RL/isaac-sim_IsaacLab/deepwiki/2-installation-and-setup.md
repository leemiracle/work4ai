<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/_lib/with-python-package-retries.sh](.github/actions/_lib/with-python-package-retries.sh)
- [.github/actions/install-ci-collect/action.yml](.github/actions/install-ci-collect/action.yml)
- [.github/actions/install-ci-run/action.yml](.github/actions/install-ci-run/action.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/changelog-check.yml](.github/workflows/changelog-check.yml)
- [.github/workflows/nightly-changelog.yml](.github/workflows/nightly-changelog.yml)
- [.github/workflows/skills-check.yml](.github/workflows/skills-check.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [VERSION](VERSION)
- [apps/isaaclab.python.headless.kit](apps/isaaclab.python.headless.kit)
- [apps/isaaclab.python.headless.rendering.kit](apps/isaaclab.python.headless.rendering.kit)
- [apps/isaaclab.python.kit](apps/isaaclab.python.kit)
- [apps/isaaclab.python.rendering.kit](apps/isaaclab.python.rendering.kit)
- [apps/isaaclab.python.xr.openxr.headless.kit](apps/isaaclab.python.xr.openxr.headless.kit)
- [apps/isaaclab.python.xr.openxr.kit](apps/isaaclab.python.xr.openxr.kit)
- [docker/cluster/osmo_multi_gpu_workflow.yaml](docker/cluster/osmo_multi_gpu_workflow.yaml)
- [docs/_redirect/index.html](docs/_redirect/index.html)
- [docs/source/features/hpc_clusters.rst](docs/source/features/hpc_clusters.rst)
- [docs/source/isaaclab/installation.rst](docs/source/isaaclab/installation.rst)
- [docs/source/refs/release_notes.rst](docs/source/refs/release_notes.rst)
- [tools/changelog/cli.py](tools/changelog/cli.py)
- [tools/changelog/test/test_cli.py](tools/changelog/test/test_cli.py)

</details>



This page provides a high-level overview of installing and running Isaac Lab 3.0 using modern package management tools like `uv`, Kit application configuration files, containerized Docker environments, and high-performance cluster deployments. Isaac Lab unifies robot learning workflows across multiple backends, requiring careful alignment of system dependencies, Python versions, and runtime configurations [README.md:20-24]().

For detailed instructions, architecture considerations, and platform-specific edge cases, refer to the respective child pages linked below.

Sources: [README.md:20-24]()

---

## 2.1. Installation Methods

Isaac Lab 3.0 leverages `uv` as the primary dependency and environment manager, replacing legacy shell-script wrappers. Installation involves anchoring to a specific release of NVIDIA Isaac Sim (version 6.2.0) and Python 3.12, alongside matching PyTorch and CUDA builds [README.md:7-10](). Workstations require robust hardware specifications including at least 32 GB RAM, 16 GB GPU VRAM, and up-to-date NVIDIA production drivers.

Optional integrations and backends are enabled via modular extras during `uv sync` or `uv run` invocations [README.md:17-18](). Asset caching and environment configuration ensure reproducible local development.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInstall["UserInstallationRequest"]
        SimReq["IsaacSim620AndPython312"]
    end
    
    subgraph "CodeEntitySpace"
        PyProject["pyproject.toml"]
        UVSync["uv_sync_command"]
        ExtraFlags["extra_integrations_flag"]
    end
    
    UserInstall --> SimReq
    SimReq --> PyProject
    PyProject --> UVSync
    UVSync --> ExtraFlags
```
**Diagram: Installation Configuration Routing to Code Entities**

Sources: [README.md:7-10](), [README.md:17-18]()

For details, see [Installation Methods](#2.1).

---

## 2.2. The isaaclab CLI and uv Workflows

The unified `isaaclab` command-line interface provides streamlined entrypoints for training, evaluation, environment inspection, benchmarking, and policy export. Powered by `uv run` and `uv sync` workflows, commands automatically resolve package environments without requiring manual virtual environment activation [README.md:122-126]().

Key utility subcommands include task verification via `zero_agent` and `random_agent`, runtime benchmarking, task enumeration, and code formatting hooks [README.md:122-126]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLICommand["UnifiedCLICommand"]
        TaskExecution["TaskTrainingAndPlayback"]
    end
    
    subgraph "CodeEntitySpace"
        UVRun["uv_run_executable"]
        IsaacLabCLI["isaaclab_cli_entrypoint"]
        ScriptModules["scripts_modules_directory"]
    end
    
    CLICommand --> UVRun
    UVRun --> IsaacLabCLI
    IsaacLabCLI --> ScriptModules
    ScriptModules --> TaskExecution
```
**Diagram: CLI Invocation Mapping to Execution Scripts**

Sources: [README.md:122-126]()

For details, see [The isaaclab CLI and uv Workflows](#2.2).

---

## 2.3. Application Configuration (.kit files)

Omniverse Kit experience files (`.kit`) define how the underlying simulation runtime initializes, specifying extension dependencies, rendering pipelines, headless vs. GUI modes, physics subsystems, and Extended Reality (XR) streaming configurations [apps/isaaclab.python.kit:1-68](), [apps/isaaclab.python.headless.kit:1-40](), [apps/isaaclab.python.xr.openxr.kit:1-57](). 

Isaac Lab 3.0 also supports kit-less execution paths where physics backends (such as Newton or standalone PhysX) bypass the heavy Kit application framework entirely for maximum throughput and reduced overhead [docs/source/refs/release_notes.rst:62-77]().

Sources: [apps/isaaclab.python.kit:1-68](), [apps/isaaclab.python.headless.kit:1-40](), [apps/isaaclab.python.xr.openxr.kit:1-57](), [docs/source/refs/release_notes.rst:62-77]()

For details, see [Application Configuration (.kit files)](#2.3).

---

## 2.4. Docker Deployment

Containerized deployments ensure consistency across development, testing, and cloud environments. Isaac Lab uses container orchestration scripts (`container.py` and `container.sh`), base and specialist Dockerfiles (`Dockerfile.base`, `Dockerfile.curobo`, `Dockerfile.kitless`), and `docker-compose` profiles to manage runtime volumes, GPU passthrough, and X11 graphics forwarding [docs/source/refs/release_notes.rst:119-132](). 

Containers share the same `uv` dependency lock files to guarantee version parity with local workstations [README.md:17-18]().

Sources: [docs/source/refs/release_notes.rst:119-132](), [README.md:17-18]()

For details, see [Docker Deployment](#2.4).

---

## 2.5. Cloud and Cluster Deployment

For large-scale reinforcement learning and parallel policy generation, Isaac Lab supports distributed cluster architectures. Workflows integrate with cluster resource managers like SLURM and PBS using Singularity or Apptainer container images [docs/source/features/hpc_clusters.rst:1-15](). 

Additionally, multi-GPU training orchestration via NVIDIA OSMO (`docker/cluster/osmo_multi_gpu_workflow.yaml`) and cloud deployment configurations enable high-throughput scaling beyond single-node hardware limits [.pre-commit-config.yaml:23-26]().

Sources: [.pre-commit-config.yaml:23-26](), [docs/source/features/hpc_clusters.rst:1-15]()

For details, see [Cloud and Cluster Deployment](#2.5).

---

