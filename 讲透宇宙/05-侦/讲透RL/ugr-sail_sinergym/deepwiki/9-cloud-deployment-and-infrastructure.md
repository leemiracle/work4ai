<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 9 Cloud Deployment and Infrastructure · fetched 2026-12-07 -->

# Cloud Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [docs/source/pages/controllers.rst](docs/source/pages/controllers.rst)
- [docs/source/pages/installation.rst](docs/source/pages/installation.rst)
- [poetry.lock](poetry.lock)
- [sinergym/utils/gcloud.py](sinergym/utils/gcloud.py)

</details>



This document covers Sinergym's cloud deployment capabilities, containerization infrastructure, and distributed computing features. It explains how to deploy Sinergym experiments on cloud platforms, use Docker containers for consistent environments, and leverage CI/CD pipelines for automated deployment.

For information about local installation and manual setup, see [Installation and Setup](#2). For details about experiment tracking and monitoring, see [Logging and Monitoring](#8).

## Container Infrastructure

Sinergym provides comprehensive Docker containerization supporting both production deployments and development environments. The container infrastructure uses a multi-stage approach with configurable dependency installation.

### Production Container Architecture

```mermaid
graph TB
    subgraph "Base Container Build Process"
        A["ubuntu:24.04"] --> B["System Package Installation"]
        B --> C["EnergyPlus 24.1.0 Installation"]
        C --> D["Python 3.12 + Poetry Setup"]
        D --> E["Application Code Copy"]
        E --> F["Poetry Dependency Installation"]
    end
    
    subgraph "Build Arguments Configuration"
        G["SINERGYM_EXTRAS"] --> H["Optional Dependencies"]
        I["WANDB_API_KEY"] --> J["Environment Variables"]
        K["ENERGYPLUS_VERSION"] --> L["EnergyPlus Configuration"]
    end
    
    subgraph "Final Container Variants"
        M["Production Container"]
        N["Development Container"]
        O["CI/CD Container"]
    end
    
    F --> M
    F --> N
    F --> O
    
    H --> F
    J --> F
    L --> C
```

**Container Build Process**

The main production container follows a structured build process defined in [Dockerfile:1-121](). The container setup includes:

- **Base System**: Ubuntu 24.04 LTS with essential build tools
- **EnergyPlus Integration**: Automated download and installation of EnergyPlus 24.1.0
- **Python Environment**: Python 3.12 with Poetry dependency management  
- **Application Deployment**: Full Sinergym codebase with configurable extras

**Build Configuration Options**

The container supports flexible configuration through build arguments:

```bash
docker build -t sinergym:latest --build-arg SINERGYM_EXTRAS="drl notebooks gcloud" .
```

Available `SINERGYM_EXTRAS` options include:
- `drl`: Deep reinforcement learning dependencies (Stable Baselines 3)
- `notebooks`: Jupyter notebook support
- `gcloud`: Google Cloud Platform integration
- `extras`: All optional dependencies

Sources: [Dockerfile:47-54](), [docs/source/pages/installation.rst:43-49]()

### Development Container Environment

```mermaid
graph LR
    subgraph "Development Container Stack"
        A["devcontainer.json"] --> B["VS Code Integration"]
        C[".devcontainer/Dockerfile"] --> D["Development Dependencies"]
        E["Poetry Configuration"] --> F["All Dependency Groups"]
    end
    
    subgraph "Development Features"
        G["Code Extensions"]
        H["Testing Tools"]  
        I["Documentation Build"]
        J["Linting & Formatting"]
    end
    
    B --> G
    D --> H
    D --> I
    D --> J
    F --> D
```

The development environment uses a specialized container configuration optimized for development workflows. The development container includes all dependency groups by default through `poetry install --no-interaction` at [.devcontainer/Dockerfile:111]().

**VS Code Integration**

The development container integrates seamlessly with Visual Studio Code through [.devcontainer/devcontainer.json:1-83](). Key features include:

- **Environment Variables**: Automatic WANDB_API_KEY injection from host
- **Extensions**: Pre-configured development extensions including Python, testing, and documentation tools
- **Terminal Configuration**: Multiple shell options (bash, zsh, fish, tmux)

Sources: [.devcontainer/Dockerfile:1-116](), [.devcontainer/devcontainer.json:1-83]()

## Google Cloud Platform Integration

Sinergym provides comprehensive Google Cloud Platform integration for distributed computing and storage operations through the `sinergym.utils.gcloud` module.

### Cloud Storage Operations

```mermaid
graph TB
    subgraph "Storage Client Operations"
        A["storage.Client"] --> B["init_storage_client()"]
        B --> C["Bucket Operations"]
    end
    
    subgraph "File Operations"
        D["read_from_bucket()"] --> E["Download Files/Directories"]
        F["upload_to_bucket()"] --> G["Upload Files/Directories"]
    end
    
    subgraph "Authentication Methods"
        H["Service Account Token"] --> I["get_service_account_token()"]
        J["Local Credentials"] --> K["Default Authentication"]
    end
    
    C --> D
    C --> F
    I --> C
    K --> C
```

**Storage Client Initialization**

The Google Cloud Storage client is initialized through `init_storage_client()` at [sinergym/utils/gcloud.py:13-21](). This function creates a storage client object that handles authentication automatically based on the environment.

**File Transfer Operations**

The module provides bidirectional file transfer capabilities:

- **Download**: `read_from_bucket(client, bucket_name, blob_prefix)` recursively downloads files from GCS to local filesystem
- **Upload**: `upload_to_bucket(client, src_path, dest_bucket_name, dest_path)` recursively uploads local files/directories to GCS

Sources: [sinergym/utils/gcloud.py:26-71]()

### Compute Engine Management

```mermaid
graph TB
    subgraph "Instance Management"
        A["Container Instance"] --> B["get_service_account_token()"]
        B --> C["Instance Group Operations"]  
    end
    
    subgraph "MIG Operations"
        D["_get_instance_group_len()"] --> E["Count Instances"]
        F["delete_instance_MIG_from_container()"] --> G["Instance Deletion"]
    end
    
    subgraph "Deletion Logic"
        H["Single Instance?"] --> I["Delete Entire MIG"]
        H --> J["Delete Specific Instance"]
    end
    
    C --> D
    C --> F
    G --> H
```

**Managed Instance Groups (MIG) Integration**

The cloud utilities support Managed Instance Groups for scalable compute deployments. The `delete_instance_MIG_from_container()` function at [sinergym/utils/gcloud.py:110-144]() provides intelligent instance management:

- **Single Instance**: Deletes the entire MIG when only one instance remains
- **Multiple Instances**: Removes only the current instance from the MIG

**Environment Configuration**

Cloud operations require specific environment variables:
- `gce_project_id`: Google Cloud project identifier
- `gce_zone`: Compute Engine zone
- `HOSTNAME`: Current instance hostname

Sources: [sinergym/utils/gcloud.py:75-144]()

## CI/CD Pipeline Architecture

The project implements automated CI/CD workflows using GitHub Actions for continuous integration and deployment processes.

### Automated Changelog Generation

```mermaid
graph LR
    subgraph "Trigger Events"
        A["Pull Request Opened"] --> D["Workflow Execution"]
        B["Pull Request Synchronized"] --> D
    end
    
    subgraph "Changelog Process"
        D --> E["Checkout Repository"]
        E --> F["Fetch All Branches"]
        F --> G["Generate Commit Log"]
        G --> H["Update PR Description"]
    end
    
    subgraph "Git Operations"
        I["git merge-base origin/main HEAD"] --> J["Find Common Ancestor"]
        J --> K["git log --pretty=format --no-merges"]
        K --> L["Format Changelog"]
    end
    
    G --> I
    L --> H
```

**Workflow Configuration**

The changelog generation workflow is defined in [.github/workflows/changelog.yml:1-43](). The workflow triggers on pull request events and automatically generates a changelog based on commit history.

**Changelog Generation Process**

The workflow performs the following operations:
1. **Repository Setup**: Checkout with full history (`fetch-depth: 0`)
2. **Branch Synchronization**: Fetch all remote branches
3. **Commit Analysis**: Generate changelog from merge base to HEAD
4. **PR Update**: Automatically update pull request description with changelog

Sources: [.github/workflows/changelog.yml:1-43]()

## Development Environment Configuration

The development environment supports multiple configuration approaches for different development workflows and deployment scenarios.

### Poetry Dependency Management

```mermaid
graph TB
    subgraph "Dependency Groups"
        A["main"] --> B["Core Dependencies"]
        C["drl"] --> D["Deep RL Libraries"]
        E["gcloud"] --> F["Google Cloud SDK"]
        G["doc"] --> H["Documentation Tools"]
        I["test"] --> J["Testing Framework"]
        K["format"] --> L["Code Formatting"]
    end
    
    subgraph "Installation Commands"
        M["poetry install --no-interaction"] --> N["All Dependencies"]
        O["poetry install --only main"] --> P["Production Only"]
        Q["poetry install --extras drl"] --> R["With Optional Extras"]
    end
    
    subgraph "Environment Types"
        S["Development"] --> N
        T["Production"] --> P
        U["Specialized"] --> R
    end
```

**Dependency Group Structure**

Poetry manages dependencies through multiple groups defined in `pyproject.toml`:

- **main**: Core application dependencies
- **drl**: Stable Baselines 3 and reinforcement learning tools
- **gcloud**: Google Cloud Platform libraries  
- **doc**: Sphinx documentation tools
- **test**: pytest and testing utilities
- **format**: autopep8 and code formatting tools

**Installation Patterns**

Different installation commands serve different use cases:
- Development: `poetry install --no-interaction` (all groups)
- Production: `poetry install --only main --extras <extras>` 
- Container: Configurable via `SINERGYM_EXTRAS` build argument

Sources: [Dockerfile:116](), [.devcontainer/Dockerfile:111](), [docs/source/pages/installation.rst:111-113]()

### Environment Variable Configuration

```mermaid
graph TB
    subgraph "Container Environment"
        A["WANDB_API_KEY"] --> B["Weights & Biases Integration"]
        C["PYTHONPATH"] --> D["EnergyPlus API Access"]
        E["LC_ALL"] --> F["Locale Configuration"]
    end
    
    subgraph "Google Cloud Environment"
        G["gce_project_id"] --> H["Project Identification"]
        I["gce_zone"] --> J["Compute Zone"]
        K["HOSTNAME"] --> L["Instance Identification"]
    end
    
    subgraph "Poetry Configuration"
        M["POETRY_NO_INTERACTION"] --> N["Non-interactive Mode"]
        O["POETRY_VIRTUALENVS_CREATE"] --> P["Virtual Environment Control"]
    end
```

**Container Environment Variables**

The container environment requires several configuration variables:

- **WANDB_API_KEY**: Authentication for Weights & Biases experiment tracking
- **PYTHONPATH**: Path to EnergyPlus Python API modules  
- **LC_ALL**: Locale setting to prevent Python locale errors

**Cloud Environment Variables**

Google Cloud operations depend on runtime environment variables:
- **gce_project_id**: Google Cloud project identifier
- **gce_zone**: Compute Engine deployment zone
- **HOSTNAME**: Instance hostname for MIG operations

Sources: [Dockerfile:20-57](), [sinergym/utils/gcloud.py:101-138]()

---

