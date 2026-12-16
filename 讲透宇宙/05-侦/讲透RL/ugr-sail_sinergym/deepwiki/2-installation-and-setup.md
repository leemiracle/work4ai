<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 2 Installation and Setup · fetched 2026-12-07 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [cloudbuild.sh](cloudbuild.sh)
- [docs/source/pages/controllers.rst](docs/source/pages/controllers.rst)
- [docs/source/pages/installation.rst](docs/source/pages/installation.rst)
- [docs/source/pages/modules/sinergym.utils.common.process_algorithm_parameters.rst](docs/source/pages/modules/sinergym.utils.common.process_algorithm_parameters.rst)
- [docs/source/pages/modules/sinergym.utils.common.process_environment_parameters.rst](docs/source/pages/modules/sinergym.utils.common.process_environment_parameters.rst)
- [poetry.lock](poetry.lock)
- [tests/__init__.py](tests/__init__.py)

</details>



This document provides a complete guide to installing and setting up Sinergym for building energy simulation and reinforcement learning experiments. It covers containerized installation (recommended), manual installation, and development environment configuration.

For information about configuring environments after installation, see [Environment Configuration](#4). For details about the core architecture components, see [Core Architecture](#3).

## Installation Overview

Sinergym supports multiple installation methods with specific dependency requirements that vary by version. The framework requires EnergyPlus for building simulation, Python for the RL interface, and various optional packages for extended functionality.

```mermaid
graph TD
    A["User Installation Choice"] --> B["Docker Container\n(Recommended)"]
    A --> C["Manual Installation"]
    A --> D["Development Setup"]
    
    B --> E["Dockerfile"]
    B --> F["docker build"]
    B --> G["SINERGYM_EXTRAS args"]
    
    C --> H["Python Environment"]
    C --> I["EnergyPlus Installation"]
    C --> J["pip/poetry install"]
    
    D --> K[".devcontainer/Dockerfile"]
    D --> L["VS Code Dev Container"]
    D --> M["poetry install --no-interaction"]
    
    E --> N["Ubuntu 24.04"]
    E --> O["EnergyPlus 24.1.0"]
    E --> P["Python 3.12"]
    E --> Q["pyproject.toml"]
    
    style B fill:#e1f5fe
    style D fill:#f3e5f5
```

**Installation Process Flow**

Sources: [Dockerfile:1-121](), [.devcontainer/Dockerfile:1-116](), [docs/source/pages/installation.rst:24-83]()

## Version Compatibility Matrix

Sinergym has specific version requirements that must be matched for proper functionality:

| **Sinergym** | **Ubuntu** | **Python** | **EnergyPlus** | **Building Format** |
|--------------|------------|------------|----------------|-------------------|
| 0.0          | 18.04 LTS  | 3.6        | 8.3.0          | IDF               |
| 1.1.0        | 18.04 LTS  | 3.6        | 9.5.0          | IDF               |
| 1.7.0        | 18.04 LTS  | 3.9        | 9.5.0          | IDF               |
| 1.9.5        | 22.04 LTS  | 3.10.6     | 9.5.0          | IDF               |
| 2.4.0        | 22.04 LTS  | 3.10.6     | 9.5.0          | epJSON            |
| 2.5.0        | 22.04 LTS  | 3.10.6     | 23.1.0         | epJSON            |
| 3.3.6        | 24.04 LTS  | 3.12.3     | 23.1.0         | epJSON            |
| **3.5.8+**   | **24.04 LTS** | **3.12.3** | **24.1.0**     | **epJSON**        |

Sources: [docs/source/pages/installation.rst:7-25](), [INSTALL.md:9-18]()

## Docker Container Installation (Recommended)

Docker provides the most reliable installation method by ensuring all dependencies and versions are correctly configured. The container includes Ubuntu, EnergyPlus, Python, and Sinergym with all necessary dependencies.

### Basic Container Build

```bash
docker build -t sinergym:latest .
```

### Container Build with Optional Dependencies

```bash
docker build -t sinergym:latest --build-arg SINERGYM_EXTRAS="drl notebooks gcloud" .
```

### Available Optional Dependencies

The `SINERGYM_EXTRAS` build argument accepts the following values based on `pyproject.toml` extras configuration:

- `drl`: Stable Baselines 3 and related RL libraries
- `notebooks`: Jupyter notebook support  
- `gcloud`: Google Cloud Platform integration
- `extras`: All optional packages

```mermaid
graph LR
    A["docker build"] --> B["Dockerfile"]
    B --> C["SINERGYM_EXTRAS arg"]
    C --> D["pyproject.toml\n[tool.poetry.extras]"]
    
    D --> E["drl:\nstable-baselines3\nwandb"]
    D --> F["notebooks:\njupyter\nipywidgets"]
    D --> G["gcloud:\ngoogle-cloud-storage\ngoogle-cloud-compute"]
    D --> H["extras:\nAll packages"]
    
    B --> I["poetry install\n--extras $SINERGYM_EXTRAS"]
```

**Docker Build Process with Optional Dependencies**

Sources: [Dockerfile:47-49,116](), [docs/source/pages/installation.rst:43-49]()

### Container Execution

Run the default example:
```bash
docker run -it --rm sinergym:latest
```

Execute custom commands:
```bash
docker run -it --rm sinergym:latest python scripts/train/train_agent.py
```

Interactive session:
```bash
docker run -it sinergym:latest /bin/bash
```

The default container command executes `python scripts/try_env.py` as defined in [Dockerfile:119]().

Sources: [Dockerfile:119](), [docs/source/pages/installation.rst:55-76]()

## Manual Installation

Manual installation requires setting up the Python environment and installing EnergyPlus separately. This approach provides more control but requires careful attention to version compatibility.

### Python Environment Setup

1. **Install Python 3.12** (matching container version)
2. **Set up virtual environment** (recommended)
3. **Install Sinergym via pip:**

```bash
pip install sinergym
```

**Or with optional dependencies:**
```bash
pip install sinergym[extras]
```

**Or from source using Poetry:**
```bash
poetry install --no-interaction --only main --extras "drl gcloud"
```

### EnergyPlus Installation

Sinergym requires **EnergyPlus 24.1.0** specifically. Download and install from the [EnergyPlus releases](https://energyplus.net/downloads) page.

After installation, the directory `EnergyPlus-24-1-0` should exist in your chosen location.

### Python Path Configuration

Add EnergyPlus Python API to your `PYTHONPATH`:

```bash
export PYTHONPATH="/usr/local/EnergyPlus-24-1-0:$PYTHONPATH"
```

This path matches the container configuration in [Dockerfile:21,28]().

```mermaid
graph TD
    A["Manual Installation"] --> B["Python 3.12 Setup"]
    A --> C["EnergyPlus 24.1.0"]
    A --> D["PYTHONPATH Config"]
    
    B --> E["pip install sinergym"]
    B --> F["poetry install"]
    
    C --> G["Download .sh installer"]
    C --> H["Execute installer"]
    C --> I["EnergyPlus-24-1-0/ directory"]
    
    D --> J["export PYTHONPATH=\n/usr/local/EnergyPlus-24-1-0"]
    
    E --> K["sinergym package"]
    F --> L["pyproject.toml dependencies"]
    
    I --> J
    J --> M["Python API Access"]
```

**Manual Installation Dependencies**

Sources: [docs/source/pages/installation.rst:95-127](), [Dockerfile:15-28]()

## Development Environment Setup

Sinergym provides comprehensive development environment support through VS Code Dev Containers and Poetry dependency management.

### VS Code Dev Container (Recommended)

The `.devcontainer` configuration automatically sets up a complete development environment:

1. **Open repository in VS Code**
2. **Click "Reopen in Container"** when prompted
3. **Wait for automatic setup** including all development dependencies

The dev container uses [.devcontainer/Dockerfile]() which installs all development packages via `poetry install --no-interaction`.

### Manual Development Setup

For development without VS Code:

```bash
# Clone repository
git clone https://github.com/ugr-sail/sinergym
cd sinergym

# Install all development dependencies
poetry install --no-interaction
```

This installs all dependency groups defined in `pyproject.toml` including testing, documentation, and formatting tools.

### Development Dependencies Structure

```mermaid
graph TD
    A["poetry install\n--no-interaction"] --> B["pyproject.toml"]
    
    B --> C["[tool.poetry.dependencies]\nMain packages"]
    B --> D["[tool.poetry.group.test]\nTesting tools"]
    B --> E["[tool.poetry.group.doc]\nDocumentation"]
    B --> F["[tool.poetry.group.format]\nCode formatting"]
    
    C --> G["gymnasium\nnumpy\npandas"]
    D --> H["pytest\npytest-cov"]
    E --> I["sphinx\nsphinx-rtd-theme"]
    F --> J["autopep8\nblack"]
    
    K[".devcontainer/devcontainer.json"] --> L["VS Code Extensions"]
    L --> M["Python\nJupyter\nDocker"]
```

**Development Environment Configuration**

Sources: [.devcontainer/Dockerfile:111](), [.devcontainer/devcontainer.json:41-81](), [docs/source/pages/installation.rst:135-151]()

## Installation Verification

Verify your installation using the automated test suite:

```bash
pytest tests/ -vv
```

This requires test dependencies to be installed. The test suite runs automatically on GitHub Actions using the same Dockerfile configuration for continuous integration.

### Basic Functionality Test

Run the default example script to verify core functionality:

```bash
python scripts/try_env.py
```

This script is the default command in both container configurations and provides a minimal working example of Sinergym operation.

Sources: [docs/source/pages/installation.rst:159-162](), [Dockerfile:119](), [tests/__init__.py:1-9]()

## Cloud Deployment Setup

Sinergym includes Google Cloud Platform integration for running experiments at scale. The `cloudbuild.sh` script automates container deployment to Google Artifact Registry:

```bash
./cloudbuild.sh -p PROJECT_ID -r REGION -e "drl gcloud"
```

This builds and pushes containerized Sinergym with cloud dependencies to GCP for distributed execution.

For detailed cloud configuration, see [Google Cloud Integration](#9.1).

Sources: [cloudbuild.sh:1-31](), [docs/source/pages/installation.rst:165-168]()

---

