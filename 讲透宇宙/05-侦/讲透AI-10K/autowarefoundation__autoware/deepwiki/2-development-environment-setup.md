<!-- source: DeepWiki mcp.deepwiki.com · repo autowarefoundation/autoware · page 2 Development Environment Setup · fetched 2026-11-19 -->

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ansible/playbooks/docker.yaml](ansible/playbooks/docker.yaml)
- [ansible/playbooks/install_docker.yaml](ansible/playbooks/install_docker.yaml)
- [ansible/playbooks/openadkit.yaml](ansible/playbooks/openadkit.yaml)
- [ansible/playbooks/role_rmw_implementation.yaml](ansible/playbooks/role_rmw_implementation.yaml)
- [ansible/playbooks/universe.yaml](ansible/playbooks/universe.yaml)
- [setup-dev-env.sh](setup-dev-env.sh)

</details>



This document provides an overview of the two primary methods for setting up an Autoware development environment: native installation using the setup script and Docker-based containerized development. It covers the prerequisites, workflow differences, and guidance for selecting the appropriate method based on your development needs.

For detailed information about specific setup components:
- Setup script usage and options: see [Setup Script (setup-dev-env.sh)](#2.1)
- Ansible provisioning system details: see [Ansible Roles and Playbooks](#2.2)
- GPU development environment: see [CUDA and TensorRT Installation](#2.3)
- ML model downloads: see [ML Model Artifacts](#2.4)

## Overview

Autoware supports two distinct approaches to environment provisioning:

1.  **Native Installation** - Uses `setup-dev-env.sh` to install dependencies directly on the host system via Ansible playbooks.
2.  **Docker-Based Development** - Uses containerized environments with pre-configured dependencies, orchestrated via scripts in the `docker/` directory.

Both methods support multi-architecture deployments (amd64/arm64) and multiple ROS distributions (Humble/Jazzy), with optional NVIDIA GPU acceleration.

> [!WARNING]
> The `setup-dev-env.sh` script and several Ansible playbooks are currently **deprecated** and scheduled for removal on 2026-05-24. Users are encouraged to migrate to the new Ansible command structure: `bash ansible/scripts/install-ansible.sh && ansible-playbook autoware.dev_env.install_dev_env`.

**Sources:** [setup-dev-env.sh:1-14](), [ansible/playbooks/universe.yaml:1-2]()

## Setup Method Comparison

The following table summarizes the key differences between the two setup approaches:

| Aspect | Native Installation | Docker-Based |
| :--- | :--- | :--- |
| **Entry Point** | `setup-dev-env.sh` | `docker/build.sh` |
| **Installation Target** | Host system | Container images |
| **Provisioning Method** | Ansible playbooks | Multi-stage Dockerfiles |
| **Workspace Location** | User-defined (e.g., `~/autoware`) | `/autoware` (container) |
| **GPU Support** | Optional NVIDIA libraries | Base and CUDA image variants |
| **Development Tools** | Optional (pre-commit, clang-format) | Included in `-devel` images |
| **System Impact** | Modifies host system | Isolated in containers |
| **Best For** | Active development, debugging | CI/CD, reproducible builds |

**Sources:** [setup-dev-env.sh:17-32](), [ansible/playbooks/universe.yaml:45-73](), [ansible/playbooks/docker.yaml:24-29]()

## Setup Method Selection Workflow

```mermaid
graph TB
    START["Development Environment<br/>Setup Required"]
    
    Q1{"Need to modify<br/>system dependencies<br/>or build tools?"}
    Q2{"CI/CD or<br/>multi-platform<br/>builds?"}
    Q3{"GPU-accelerated<br/>perception<br/>required?"}
    Q4{"Active code<br/>development vs<br/>runtime only?"}
    
    NATIVE_FULL["Native Installation<br/>setup-dev-env.sh"]
    NATIVE_GPU["Native + NVIDIA<br/>setup-dev-env.sh<br/>(prompt_install_nvidia=y)"]
    DOCKER_DEVEL["Docker Development<br/>(devel images)"]
    DOCKER_CUDA["Docker CUDA<br/>(cuda images)"]
    DOCKER_RUNTIME["Docker Runtime<br/>(runtime images)"]
    
    START --> Q1
    Q1 -->|Yes| NATIVE_FULL
    Q1 -->|No| Q2
    
    Q2 -->|Yes| Q4
    Q2 -->|No| Q3
    
    Q3 -->|Yes| NATIVE_GPU
    Q3 -->|No| NATIVE_FULL
    
    Q4 -->|Development| DOCKER_DEVEL
    Q4 -->|Runtime| DOCKER_RUNTIME
    
    DOCKER_DEVEL --> Q3
    Q3 -->|Yes<br/>GPU| DOCKER_CUDA
    Q3 -->|No| DOCKER_DEVEL
```

**Sources:** [setup-dev-env.sh:55-66](), [ansible/playbooks/universe.yaml:60-66]()

## Prerequisites

Both setup methods require a base Ubuntu system with specific prerequisites:

### System Requirements

| Requirement | Specification |
| :--- | :--- |
| **Operating System** | Ubuntu 22.04 or 24.04 |
| **Architecture** | x86_64 (amd64) or aarch64 (arm64) |
| **ROS Distribution** | Humble (22.04) or Jazzy (24.04) |

The setup scripts perform OS verification to ensure compatibility.

**Sources:** [ansible/playbooks/universe.yaml:27-30](), [ansible/playbooks/openadkit.yaml:11-14]()

### Required Tools

The `setup-dev-env.sh` script automatically handles the installation of bootstrap tools:
- **sudo**: For privilege escalation [setup-dev-env.sh:168-171]()
- **git**: For repository management [setup-dev-env.sh:174-177]()
- **pipx**: To manage the **Ansible** installation [setup-dev-env.sh:186-194]()

## Native Installation Architecture

The native installation workflow uses `setup-dev-env.sh` as the orchestrator, which configures and executes Ansible playbooks.

### Orchestration Flow

```mermaid
graph TB
    subgraph "Entry Point: setup-dev-env.sh"
        INIT["Initialize variables<br/>(ros-distro, data-dir)"]
        PARSE["Parse CLI Arguments<br/>(--no-nvidia, --runtime, --module)"]
    end
    
    subgraph "Bootstrap"
        INSTALL_TOOLS["Install sudo, git, pipx"]
        INSTALL_ANSIBLE["pipx install ansible==10.*"]
        GALAXY["ansible-galaxy collection install<br/>-r ansible-galaxy-requirements.yaml"]
    end
    
    subgraph "Playbook Execution"
        SELECT_PB{"Select Playbook"}
        PB_UNIVERSE["autoware.dev_env.universe"]
        PB_OPENADKIT["autoware.dev_env.openadkit"]
        PB_DOCKER["autoware.dev_env.docker"]
        
        RUN["ansible-playbook<br/>(with extra-vars)"]
    end
    
    INIT --> PARSE
    PARSE --> INSTALL_TOOLS
    INSTALL_TOOLS --> INSTALL_ANSIBLE
    INSTALL_ANSIBLE --> GALAXY
    GALAXY --> SELECT_PB
    
    SELECT_PB -->|default| PB_UNIVERSE
    SELECT_PB -->|openadkit| PB_OPENADKIT
    SELECT_PB -->|docker| PB_DOCKER
    
    PB_UNIVERSE --> RUN
    PB_OPENADKIT --> RUN
    PB_DOCKER --> RUN
```

**Sources:** [setup-dev-env.sh:35-208]()

### Native Installation Command Examples

```bash
# Full development environment with GPU support (default)
./setup-dev-env.sh

# Non-interactive CI installation, skipping NVIDIA drivers
./setup-dev-env.sh -y --no-nvidia

# Install specific ROS distribution
./setup-dev-env.sh --ros-distro jazzy

# Setup Docker engine and NVIDIA container toolkit
./setup-dev-env.sh docker
```

**Sources:** [setup-dev-env.sh:17-32](), [setup-dev-env.sh:80-83]()

## Ansible Playbook Structure

The provisioning logic is modularized into Ansible roles. The `universe.yaml` playbook serves as the primary entry point for a full Autoware Universe setup.

### Role Execution Order

The playbook executes roles in the following categories:
1.  **Base Dependencies**: `ros2`, `ros2_dev_tools`, `rmw_implementation`, `build_tools`.
2.  **Module Dependencies**: `acados`, `geographiclib`.
3.  **NVIDIA Stack**: `cuda`, `tensorrt`, `spconv` (conditional on `prompt_install_nvidia`).
4.  **Development Tools**: `dev_tools` (conditional on `install_devel`).
5.  **Artifacts**: `artifacts` (conditional on `prompt_download_artifacts`).

**Sources:** [ansible/playbooks/universe.yaml:45-77]()

## Docker-Based Development

For users preferring isolation, Autoware provides Docker-based environments. The `docker.yaml` playbook (or its successor `install_docker.yaml`) prepares the host to run these containers.

### Docker Host Setup

The setup ensures the following are installed:
- **Docker Engine**: The core container runtime.
- **NVIDIA Container Toolkit**: Enables GPU passthrough to containers.

```mermaid
graph LR
    subgraph "Host Preparation (Ansible)"
        DOCKER_ENG["role: docker_engine"]
        NV_TOOLKIT["role: nvidia_container_toolkit"]
    end
    
    subgraph "Docker Stack"
        BASE["Dockerfile.base"]
        DEVEL["-devel images"]
        RUNTIME["runtime images"]
    end
    
    DOCKER_ENG --> BASE
    NV_TOOLKIT --> DEVEL
```

**Sources:** [ansible/playbooks/docker.yaml:25-29](), [ansible/playbooks/install_docker.yaml:10-16]()

## Post-Setup: Artifacts and ML Models

Regardless of the installation method, Autoware requires various ML model artifacts (ONNX files) for perception and planning modules. These are managed by the `artifacts` role, which can be triggered during setup.

- **Data Directory**: Default is `$HOME/autoware_data`.
- **Download Option**: Enabled via `--download-artifacts` in the setup script.

**Sources:** [setup-dev-env.sh:27-29](), [setup-dev-env.sh:142-155](), [ansible/playbooks/universe.yaml:72-73]()

---

