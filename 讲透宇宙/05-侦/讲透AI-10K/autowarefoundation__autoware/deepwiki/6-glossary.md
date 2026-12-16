<!-- source: DeepWiki mcp.deepwiki.com · repo autowarefoundation/autoware · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-release.yaml](.github/workflows/github-release.yaml)
- [.markdown-link-check.json](.markdown-link-check.json)
- [.pre-commit-config-optional.yaml](.pre-commit-config-optional.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.webauto-ci.yaml](.webauto-ci.yaml)
- [ansible/playbooks/docker.yaml](ansible/playbooks/docker.yaml)
- [ansible/playbooks/install_docker.yaml](ansible/playbooks/install_docker.yaml)
- [ansible/roles/agnocast/README.md](ansible/roles/agnocast/README.md)
- [ansible/roles/agnocast/defaults/main.yaml](ansible/roles/agnocast/defaults/main.yaml)
- [ansible/roles/agnocast/meta/main.yaml](ansible/roles/agnocast/meta/main.yaml)
- [ansible/roles/agnocast/tasks/main.yaml](ansible/roles/agnocast/tasks/main.yaml)
- [ansible/roles/artifacts/README.md](ansible/roles/artifacts/README.md)
- [ansible/roles/artifacts/tasks/main.yaml](ansible/roles/artifacts/tasks/main.yaml)
- [ansible/roles/cuda/README.md](ansible/roles/cuda/README.md)
- [ansible/roles/dev_tools/README.md](ansible/roles/dev_tools/README.md)
- [ansible/roles/tensorrt/README.md](ansible/roles/tensorrt/README.md)
- [ansible/roles/tensorrt/tasks/main.yaml](ansible/roles/tensorrt/tasks/main.yaml)
- [docker/README.md](docker/README.md)
- [docker/docker-bake.hcl](docker/docker-bake.hcl)
- [repositories/autoware-nightly.repos](repositories/autoware-nightly.repos)
- [repositories/autoware.repos](repositories/autoware.repos)
- [repositories/tools.repos](repositories/tools.repos)
- [setup-dev-env.sh](setup-dev-env.sh)
- [src/README.md](src/README.md)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural concepts used within the Autoware repository. It serves as a technical reference for onboarding engineers to navigate the system's modular structure and specialized tooling.

## Core Architectural Terms

### Autoware Core
The foundational layer of the Autoware system. It contains stable, high-maturity packages that define the primary interfaces and utilities used across the entire stack.
*   **Repository Pointer:** `core/autoware_core` [repositories/autoware.repos:27-30]()
*   **Key Messages:** `autoware_msgs` [repositories/autoware.repos:3-6]() and `autoware_adapi_msgs` [repositories/autoware.repos:7-10]().

### Autoware Universe
The extended functional layer containing the majority of Autoware's features, including perception, planning, and localization algorithms. It is designed to be modular, allowing for experimental or specialized components.
*   **Repository Pointer:** `universe/autoware_universe` [repositories/autoware.repos:45-48]()
*   **External Dependencies:** Includes various third-party and Tier IV extensions like `tier4_autoware_msgs` [repositories/autoware.repos:49-52]().

### Meta-Repository
The main `autowarefoundation/autoware` repository functions as a meta-repository. It does not contain the source code of the modules directly but uses `.repos` files to manage a collection of sub-repositories.
*   **Implementation:** Managed via `vcstool`.
*   **Definition Files:** `repositories/autoware.repos` [repositories/autoware.repos:1-139]() and `repositories/autoware-nightly.repos` [repositories/autoware-nightly.repos:1-42]().

---

## Infrastructure and Tooling

### Agnocast
A specialized middleware component used for high-performance data transport, often involving zero-copy operations or specific kernel-level optimizations.
*   **Implementation:** Includes a kernel module (`agnocast-kmod`) and a heap hook (`agnocast-heaphook`).
*   **Ansible Role:** `ansible/roles/agnocast` [ansible/roles/agnocast/tasks/main.yaml:1-200]()
*   **Source:** `middleware/external/agnocast` [repositories/autoware.repos:135-138]()

### Artifacts
Pre-trained Machine Learning models and large binary resources required for perception and localization tasks. These are downloaded during setup to avoid bloating source repositories.
*   **Storage:** Hosted on AWS S3 and Web.Auto.
*   **Management:** Handled by the `artifacts` Ansible role [ansible/roles/artifacts/tasks/main.yaml:1-75]().
*   **Examples:** `bevfusion` ONNX models [ansible/roles/artifacts/tasks/main.yaml:28-51]() and `yabloc` resources [ansible/roles/artifacts/tasks/main.yaml:8-15]().

### setup-dev-env.sh
The primary entry point for configuring a local development environment. It orchestrates Ansible playbooks to install ROS, CUDA, and other dependencies.
*   **Script Path:** `setup-dev-env.sh` [setup-dev-env.sh:1-209]()
*   **Key Options:** `--no-nvidia` [setup-dev-env.sh:55-58](), `--ros-distro` [setup-dev-env.sh:80-83](), and `--download-artifacts` [setup-dev-env.sh:72-75]().

---

## Docker Image Hierarchy

The Autoware Docker infrastructure uses a multi-stage build process to separate development environments from slim runtime images.

### Image Relationship Diagram
This diagram maps the natural language descriptions of images to their internal build targets defined in `docker/docker-bake.hcl`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        BaseImg["Base Image"]
        CoreDev["Core Development"]
        UniDev["Universe Development"]
        UniCUDA["Universe CUDA Runtime"]
    end

    subgraph "Code Entity Space (docker-bake.hcl)"
        target_base["target 'base'"]
        target_core_devel["target 'core-devel'"]
        target_universe_devel["target 'universe-devel'"]
        target_universe_cuda["target 'universe-cuda'"]
    end

    BaseImg -.-> target_base
    CoreDev -.-> target_core_devel
    UniDev -.-> target_universe_devel
    UniCUDA -.-> target_universe_cuda

    target_base --> target_core_devel
    target_core_devel --> target_universe_devel
    target_universe_devel --> target_universe_cuda
```
*Sources: [docker/README.md:5-27](), [docker/docker-bake.hcl:49-55]()*

### Key Docker Targets
| Target Name | Description | Code Reference |
| :--- | :--- | :--- |
| `base` | ROS base, Ansible, and system-level utilities. | [docker/docker-bake.hcl:77-84]() |
| `core-devel` | Contains compiled Autoware Core packages and headers. | [docker/docker-bake.hcl:99-110]() |
| `universe-devel-cuda` | Full development environment with CUDA/TensorRT support. | [docker/docker-bake.hcl:202-206]() |
| `universe-cuda` | Slim runtime image for deployment on GPU-enabled hardware. | [docker/docker-bake.hcl:208-212]() |

---

## Domain Concepts

### Lanelet2 Extension
An extension of the Lanelet2 library tailored for Autoware's specific map handling requirements, such as traffic light associations and lane connectivity.
*   **Repository:** `core/autoware_lanelet2_extension` [repositories/autoware.repos:23-26]()

### ADAPI (Autonomous Driving API)
A standardized interface for external applications (like HMIs or remote operators) to interact with the Autoware system.
*   **Messages:** `core/autoware_adapi_msgs` [repositories/autoware.repos:7-10]()

---

## Quality Control Concepts

### Pre-commit Hooks
Automated checks that run before every commit to ensure code quality and style consistency.
*   **Configuration:** `.pre-commit-config.yaml` [pre-commit-config.yaml:1-122]()
*   **Key Hooks:** `clang-format` for C++ [pre-commit-config.yaml:82-87](), `black` for Python [pre-commit-config.yaml:76-81](), and `shellcheck` [pre-commit-config.yaml:59-63]().

### Data Flow: Environment Setup to Build
The following diagram illustrates how setup scripts and Ansible roles translate user intent into the filesystem state required for building Autoware.

```mermaid
flowchart LR
    User(["User Input"]) --> Script["setup-dev-env.sh"]
    Script --> Ansible["Ansible Playbook: autoware.dev_env.universe"]
    
    subgraph "Ansible Roles (ansible/roles/)"
        RoleCUDA["cuda"]
        RoleTRT["tensorrt"]
        RoleArt["artifacts"]
    end

    Ansible --> RoleCUDA
    Ansible --> RoleTRT
    Ansible --> RoleArt

    RoleCUDA --> FS_CUDA["/usr/local/cuda"]
    RoleTRT --> FS_TRT["TensorRT Libs"]
    RoleArt --> FS_Data["~/autoware_data/"]

    FS_CUDA --> Build["colcon build"]
    FS_TRT --> Build
    FS_Data --> Runtime["Autoware Runtime"]
```
*Sources: [setup-dev-env.sh:91-96](), [ansible/roles/cuda/README.md:31-55](), [ansible/roles/artifacts/tasks/main.yaml:2-6]()*

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VCS** | Version Control System | Usually refers to `vcstool` used to manage `.repos` files. |
| **GHCR** | GitHub Container Registry | Where Autoware Docker images are hosted [docker/README.md:46-48](). |
| **PPA** | Personal Package Archive | Used for distributing Agnocast and other TIER IV software [ansible/roles/agnocast/tasks/main.yaml:1-3](). |
| **DKMS** | Dynamic Kernel Module Support | Used to manage the `agnocast-kmod` installation [ansible/roles/agnocast/tasks/main.yaml:176-181](). |
| **HCL** | HashiCorp Configuration Language | Used for Docker Bake configurations [docker/docker-bake.hcl:1-40](). |

---
**Sources:**
*   [repositories/autoware.repos:1-139]()
*   [setup-dev-env.sh:1-209]()
*   [docker/README.md:1-80]()
*   [docker/docker-bake.hcl:1-212]()
*   [ansible/roles/artifacts/tasks/main.yaml:1-75]()
*   [ansible/roles/agnocast/tasks/main.yaml:1-200]()
*   [ansible/roles/cuda/README.md:1-104]()
*   [.pre-commit-config.yaml:1-122]()