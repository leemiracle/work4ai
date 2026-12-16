<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 9 Setup and Deployment · fetched 2026-11-12 -->

# Setup and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [clean](clean)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [uninstall](uninstall)

</details>



This document provides a high-level guide to installing, configuring, and deploying Hummingbot. It covers the build toolchain used to compile Cython extensions, dependency management via Conda, and both source-based and Docker-based deployment workflows.

For deep technical details on the build system, see [Build System and Packaging](#9.1). For environment configuration and dependency management, see [Environment Configuration](#9.2). For Docker-specific deployment details, see [Docker Deployment](#9.3).

## Deployment Options

Hummingbot supports three primary installation types, detected by the system to determine how to load configuration and binary assets:

| Installation Type | Detection Method | Use Case |
|------------------|------------------|----------|
| **source** | Presence of `bin/` directory | Development, custom strategies, and connector development |
| **docker** | `INSTALLATION_TYPE=docker` environment variable | Production deployment and isolated environments |
| **binary** | Neither source nor docker indicators present | Pre-compiled distributions |

**Sources:** [hummingbot/client/platform.py:10-17](), [README.md:23-91](), [Dockerfile:60-60]()

## Build and Deployment Architecture

The following diagram bridges the high-level installation paths to the specific code entities responsible for the build process.

```mermaid
graph TB
    subgraph "Source Installation Path"
        INSTALL_SH["install script<br/>./install"]
        CONDA_ENV["Conda Environment<br/>setup/environment.yml"]
        COMPILE_CMD["make install<br/>Makefile:38-63"]
        SOURCE_READY["Entry Point<br/>bin/hummingbot_quickstart.py"]
    end
    
    subgraph "Docker Installation Path"
        DOCKER_COMPOSE["docker-compose.yml"]
        DOCKERFILE["Dockerfile<br/>Lines 1-82"]
        BUILDER_STAGE["builder Stage<br/>Lines 2-40"]
        RELEASE_STAGE["release Stage<br/>Lines 42-82"]
        DOCKER_RUN["make deploy<br/>Makefile:77-80"]
    end
    
    subgraph "Core Build Entities"
        SETUP_PY["setup.py<br/>Main Build Logic"]
        BUILD_EXT["BuildExt Class<br/>setup.py:17-21"]
        CYTHON_SOURCES["Cython Files<br/>hummingbot/**/*.pyx"]
        PIP_PACKAGES["pip_packages.txt<br/>setup/pip_packages.txt"]
    end
    
    INSTALL_SH --> CONDA_ENV
    CONDA_ENV --> COMPILE_CMD
    COMPILE_CMD --> SETUP_PY
    SETUP_PY --> BUILD_EXT
    BUILD_EXT --> CYTHON_SOURCES
    CYTHON_SOURCES --> SOURCE_READY
    
    DOCKER_COMPOSE --> DOCKERFILE
    DOCKERFILE --> BUILDER_STAGE
    BUILDER_STAGE --> SETUP_PY
    BUILDER_STAGE --> PIP_PACKAGES
    BUILDER_STAGE --> RELEASE_STAGE
    RELEASE_STAGE --> DOCKER_RUN
```

**Deployment Architecture**
This diagram illustrates the two primary installation paths. Source installations rely on local scripts and the `Makefile`, while Docker builds use a multi-stage `Dockerfile`. Both converge on `setup.py` for Cython compilation.

**Sources:** [setup.py:1-174](), [install:1-78](), [Dockerfile:1-82](), [Makefile:38-80]()

## Installation Workflows

### Source Installation Workflow

The source installation process is managed by the `install` script and the `Makefile`. It handles Conda environment creation, platform-specific dependency checks, and Cython compilation.

```mermaid
sequenceDiagram
    participant User
    participant Makefile
    participant InstallScript as install script
    participant Conda
    participant SetupPy as setup.py
    
    User->>Makefile: make install
    Makefile->>InstallScript: ./install
    InstallScript->>Conda: conda env create/update<br/>setup/environment.yml
    Conda-->>InstallScript: Env ready
    InstallScript->>Conda: conda develop .
    InstallScript->>InstallScript: pip install -r setup/pip_packages.txt
    
    alt Linux Platform
        InstallScript->>InstallScript: apt-get install build-essential
    end
    
    Makefile->>SetupPy: python setup.py build_ext --inplace
    SetupPy->>SetupPy: Cythonize hummingbot/**/*.pyx
    SetupPy-->>User: Installation complete
```

**Source Installation Sequence**
The sequence shows how `make install` triggers the `install` script to set up the Conda environment and then uses `setup.py` to compile performance-critical Cython modules using the `build_ext` command [setup.py:136-137]().

**Sources:** [install:1-78](), [Makefile:38-63](), [setup.py:117-148]()

### Docker Deployment Workflow

Hummingbot provides a multi-stage `Dockerfile` to separate the build environment from the runtime environment, ensuring a smaller final image.

| Stage | Purpose | Key Operations |
|-------|---------|----------------|
| **builder** | Compilation | Installs system deps (`gcc`, `g++`), creates Conda env, and runs `setup.py build_ext` [Dockerfile:2-40]() |
| **release** | Runtime | Copies artifacts from builder, sets up mount points for `/conf`, `/logs`, `/data`, and `/scripts` [Dockerfile:42-82]() |

The `Makefile` includes a `setup` target to configure the `.compose.env` file, allowing users to choose whether to include the Gateway DEX middleware [Makefile:67-75]().

**Sources:** [Dockerfile:1-82](), [Makefile:67-80](), [README.md:33-78]()

## Key Build and Config Components

### setup.py and Build System
The `setup.py` file is the heart of the build system. It defines the `BuildExt` class to customize compilation flags (e.g., removing `-Wstrict-prototypes` for C++ compatibility) [setup.py:17-21](), manages package discovery [setup.py:27-35](), and configures Cython compilation parameters such as C++ language level and parallel threading based on `os.cpu_count()` [setup.py:25-25](), [setup.py:109-116]().

For details, see [Build System and Packaging](#9.1).

### Environment and Dependencies
Hummingbot uses Conda for dependency management. The primary environment is defined in `setup/environment.yml` [setup/environment.yml:1-71](). A specialized variant for dYdX is available in `setup/environment_dydx.yml`. Packages like `aiomqtt` and `injective-py` are installed via `pip` within the Conda environment [setup/environment.yml:66-72]().

For details, see [Environment Configuration](#9.2).

### Fee Overrides Template
The configuration system includes a template for overriding default exchange fees. The `hummingbot/templates/conf_fee_overrides_TEMPLATE.yml` file provides examples for setting maker/taker fees (e.g., `binance_maker_percent_fee`) and fixed fees for supported exchanges [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:19-22]().

**Sources:** [setup.py:1-174](), [setup/environment.yml:1-71](), [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:1-141]()

## Startup and Entry Points

The primary entry point for the application is `bin/hummingbot_quickstart.py`.

*   **Source:** Run via `make run` [Makefile:64-65]().
*   **Docker:** Executed as the default `CMD` in the Dockerfile, with error logging redirected to `./logs/errors.log` [Dockerfile:81-81]().

The application version is tracked in `hummingbot/VERSION` [hummingbot/VERSION:1-1]().

**Sources:** [Makefile:64-65](), [Dockerfile:81-81](), [hummingbot/VERSION:1-1]()

---

