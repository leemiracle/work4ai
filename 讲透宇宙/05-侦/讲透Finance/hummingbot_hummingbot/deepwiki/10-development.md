<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 10 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CURSOR_VSCODE_SETUP.md](CURSOR_VSCODE_SETUP.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)

</details>



This document provides a technical guide for developers contributing to Hummingbot. It covers the development environment setup, build system, code quality tools, and the CI/CD pipeline.

For specific details about local development workflows and testing procedures, see [Development Workflow](#10.1). For CI/CD configuration and release processes, see [CI/CD and Testing](#10.2).

## Overview

Hummingbot uses a conda-based development environment with Cython compilation for performance-critical code. The development workflow includes automated code quality checks via pre-commit hooks, comprehensive test coverage requirements, and a CI/CD pipeline that validates all changes before merging.

The codebase supports multiple installation types, including Docker-based deployment and source-based installation using a provided `Makefile` [Makefile:38-63]().

## Development Environment

### Environment Configuration

Hummingbot's development environment is defined through conda and pip package specifications. The primary environment configuration is specified in `setup/environment.yml`, which is used to create the `hummingbot` conda environment [Makefile:45-49]().

| Package Category | Purpose | Key Files/Tools |
|-----------------|---------|--------------|
| Build Tools | Compilation and packaging | `setup.py`, `Makefile` |
| Code Quality | Linting and formatting | `pre-commit` [Makefile:55]() |
| Testing | Test execution and coverage | `pytest`, `coverage`, `diff-cover` [Makefile:10-29]() |
| Core Dependencies | Application runtime | `setup/pip_packages.txt` [Makefile:54]() |

A specialized environment for dYdX integration exists at `setup/environment_dydx.yml` [Makefile:7]().

**Sources:** [Makefile:5-9](), [Makefile:45-55]()

### Installation Process

The `make install` target [Makefile:38-63]() automates the environment setup:

```mermaid
graph TB
    Start["'make install' command"]
    CheckConda["Check for Conda in PATH<br/>[Makefile:39]()"]
    CreateLogs["mkdir -p logs<br/>[Makefile:43]()"]
    CheckEnv["Check if 'hummingbot' env exists<br/>[Makefile:45]()"]
    CreateEnv["conda env create -f environment.yml<br/>[Makefile:48]()"]
    UpdateEnv["conda env update -f environment.yml<br/>[Makefile:46]()"]
    MacOSCheck{"Platform == Darwin?<br/>[Makefile:50]()"}
    InstallAppnope["conda install appnope<br/>[Makefile:51]()"]
    CondaDevelop["conda develop .<br/>[Makefile:53]()"]
    PipInstall["pip install -r setup/pip_packages.txt<br/>[Makefile:54]()"]
    PreCommit["pre-commit install<br/>[Makefile:55]()"]
    LinuxCheck{"Platform == Linux?<br/>[Makefile:56]()"}
    BuildEssential["Install build-essential<br/>[Makefile:59]()"]
    BuildExt["python setup.py build_ext --inplace<br/>[Makefile:62]()"]
    
    Start --> CheckConda
    CheckConda --> CreateLogs
    CreateLogs --> CheckEnv
    CheckEnv -->|"Exists"| UpdateEnv
    CheckEnv -->|"No"| CreateEnv
    UpdateEnv --> MacOSCheck
    CreateEnv --> MacOSCheck
    MacOSCheck -->|"Yes"| InstallAppnope
    MacOSCheck -->|"No"| CondaDevelop
    InstallAppnope --> CondaDevelop
    CondaDevelop --> PipInstall
    PipInstall --> PreCommit
    PreCommit --> LinuxCheck
    LinuxCheck -->|"Yes"| BuildEssential
    LinuxCheck -->|"No"| BuildExt
    BuildEssential --> BuildExt
```

The process performs the following key steps:
1. **Environment Management**: Creates or updates the `hummingbot` conda environment [Makefile:45-49]().
2. **Development Mode**: Adds the project directory to module search paths via `conda develop .` [Makefile:53]().
3. **Dependency Sync**: Installs pip packages and pre-commit hooks [Makefile:54-55]().
4. **Compilation**: Compiles Cython extensions using `build_ext --inplace` [Makefile:62]().

**Sources:** [Makefile:38-63]()

## Build and Compilation System

### Cython Compilation

Hummingbot uses Cython to compile performance-critical Python modules to C extensions. The compilation is triggered during installation [Makefile:62]() and is ignored by version control via `.gitignore` rules for `.so`, `.pyd`, `.c`, and `.cpp` files [ .gitignore:31-41]().

**Sources:** [Makefile:62](), [.gitignore:31-41]()

### Docker Deployment

The Docker-based workflow uses `docker-compose.yml` to orchestrate the Hummingbot client and optional Gateway service [docker-compose.yml:1-46]().

```mermaid
graph TB
    subgraph "Docker Services [docker-compose.yml]()"
        HB["hummingbot service<br/>[docker-compose.yml:2]()"]
        GW["gateway service (optional)<br/>[docker-compose.yml:32]()"]
    end
    
    subgraph "Volume Mounts"
        Conf["./conf -> /home/hummingbot/conf<br/>[docker-compose.yml:9]()"]
        Logs["./logs -> /home/hummingbot/logs<br/>[docker-compose.yml:14]()"]
        Certs["./certs -> /home/gateway/certs<br/>[docker-compose.yml:42]()"]
    end
    
    HB --- Conf
    HB --- Logs
    GW --- Certs
```

The `make setup` command configures the environment for Gateway inclusion [Makefile:67-75](), while `make deploy` launches the containers [Makefile:77-79]().

**Sources:** [docker-compose.yml:1-46](), [Makefile:67-83]()

## Continuous Integration Pipeline

The GitHub Actions workflow enforces code quality and test stability [.github/workflows/workflow.yml:1-140]().

```mermaid
graph TB
    subgraph "run_client Job [workflow.yml:11-33]()"
        CheckDiff["technote-space/get-diff-action<br/>[workflow.yml:23]()"]
    end
    
    subgraph "build_hummingbot Job [workflow.yml:34-115]()"
        CondaCache["Cache conda dependencies<br/>[workflow.yml:57-67]()"]
        InstallHB["Install env and HB<br/>[workflow.yml:70-74]()"]
        PreCommit["Run pre-commit on diff<br/>[workflow.yml:77-87]()"]
        RunTests["make test<br/>[workflow.yml:89-95]()"]
        DiffCover["diff-cover --fail-under=80<br/>[workflow.yml:105-114]()"]
    end
    
    CheckDiff --> CondaCache
    CondaCache --> InstallHB
    InstallHB --> PreCommit
    PreCommit --> RunTests
    RunTests --> DiffCover
```

### Quality Standards
- **Pre-commit**: Hooks are executed against modified files in pull requests [workflow.yml:84]().
- **Testing**: The `make test` command executes the stable test suite while ignoring specific experimental or heavy connectors [Makefile:10-18]().
- **Coverage**: A minimum of 80% differential coverage is required for PRs [workflow.yml:114](), [CONTRIBUTING.md:91]().

**Sources:** [.github/workflows/workflow.yml](), [Makefile:10-18](), [CONTRIBUTING.md:89-96]()

## Configuration and Fees

Developers working on connectors must interact with the fee override system. The `hummingbot/templates/conf_fee_overrides_TEMPLATE.yml` provides a blueprint for exchange-specific fee settings, including maker/taker percentages and fixed fees [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:1-22](). These templates are used by the `TradeFeeSchemaLoader` to configure exchange behavior at runtime [hummingbot/core/utils/estimate_fee.py:26]().

**Sources:** [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](), [hummingbot/core/utils/estimate_fee.py:10-46]()

---

