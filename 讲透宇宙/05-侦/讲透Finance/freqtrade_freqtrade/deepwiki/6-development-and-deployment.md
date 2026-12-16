<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade · page 6 Development and Deployment · fetched 2026-11-12 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/docker-tags/action.yml](.github/actions/docker-tags/action.yml)
- [.github/workflows/binance-lev-tier-update.yml](.github/workflows/binance-lev-tier-update.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/devcontainer-build.yml](.github/workflows/devcontainer-build.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/docker-update-readme.yml](.github/workflows/docker-update-readme.yml)
- [.github/workflows/packages-cleanup.yml](.github/workflows/packages-cleanup.yml)
- [.github/workflows/pre-commit-types-update.yml](.github/workflows/pre-commit-types-update.yml)
- [.github/workflows/pre-commit-update.yml](.github/workflows/pre-commit-update.yml)
- [.github/workflows/zizmor_action.yml](.github/workflows/zizmor_action.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [freqtrade/loggers/json_formatter.py](freqtrade/loggers/json_formatter.py)
- [freqtrade/plugins/pairlist/CrossMarketPairList.py](freqtrade/plugins/pairlist/CrossMarketPairList.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This page provides an overview of the development workflow, deployment strategies, and infrastructure used to build, test, and distribute Freqtrade. It covers local development environment setup, code quality tools, the CI/CD pipeline, Docker containerization, and PyPI distribution.

For detailed information about specific aspects:
- **Development Environment Setup**: Explain how to set up a development environment, install development dependencies, configure development tools, use devcontainers, and understand the build helper scripts. For details, see [Development Environment Setup](#6.1).
- **Testing Infrastructure**: Document the testing framework (pytest), test organization, fixtures (conftest.py), mocking strategies, exchange online tests, and running tests. For details, see [Testing Infrastructure](#6.2).
- **Code Quality and CI/CD**: Document code quality tools (pre-commit, mypy, ruff), linting, type checking, CI/CD pipeline, Docker deployment, multi-architecture builds, and release process. For details, see [Code Quality and CI/CD](#6.3).

## Development Workflow Overview

The Freqtrade project follows a structured development workflow that emphasizes code quality, automated testing, and reproducible deployments. The process begins with local development setup, progresses through automated quality checks, and culminates in distribution via Docker images and PyPI packages.

### Development to Deployment Flow

```mermaid
graph TB
    subgraph "Local Development"
        Setup["setup.sh<br/>Environment Setup"]
        VEnv[".venv/<br/>Virtual Environment"]
        Install["uv pip install -e .<br/>Editable Install"]
        
        Setup --> VEnv
        VEnv --> Install
    end
    
    subgraph "Code Quality"
        PreCommit["pre-commit<br/>.pre-commit-config.yaml"]
        Ruff["ruff<br/>Linter & Formatter"]
        Mypy["mypy<br/>Type Checker"]
        Pytest["pytest<br/>Test Runner"]
        
        PreCommit --> Ruff
        PreCommit --> Mypy
        PreCommit --> Pytest
    end
    
    subgraph "CI/CD Pipeline"
        GHActions[".github/workflows/ci.yml<br/>GitHub Actions"]
        Matrix["Matrix Tests<br/>OS × Python Version"]
        Lint["Ruff & Mypy Checks"]
        Tests["Test Suite<br/>pytest --random-order"]
        Build["Build Distributions<br/>python -m build"]
        
        GHActions --> Matrix
        Matrix --> Lint
        Matrix --> Tests
        Tests --> Build
    end
    
    subgraph "Deployment"
        Docker["Dockerfile<br/>Container Build"]
        DockerHub["Docker Hub<br/>freqtradeorg/freqtrade"]
        PyPI["PyPI<br/>pip install freqtrade"]
        
        Build --> Docker
        Build --> PyPI
        Docker --> DockerHub
    end
    
    Install --> PreCommit
    PreCommit --> GHActions
```

**Sources:** [.github/workflows/ci.yml:1-191](), [.pre-commit-config.yaml:1-75](), [pyproject.toml:1-134]()

## Development Environment

### Dependency Management

Freqtrade uses a modular requirements structure to minimize installation overhead. The core dependencies are defined in `pyproject.toml`, while development-specific tools are listed in `requirements-dev.txt`.

```mermaid
graph TB
    Dev["requirements-dev.txt<br/>Development Tools"]
    Base["requirements.txt<br/>Core Dependencies"]
    Plot["requirements-plot.txt<br/>Plotting Support"]
    Hyperopt["requirements-hyperopt.txt<br/>Optimization Tools"]
    FreqAI["requirements-freqai.txt<br/>Machine Learning"]
    FreqAIRL["requirements-freqai-rl.txt<br/>Reinforcement Learning"]
    
    Dev --> Base
    Dev --> Plot
    Dev --> Hyperopt
    Dev --> FreqAI
    Dev --> FreqAIRL
    
    Base --> Core["ccxt, SQLAlchemy,<br/>pandas, numpy,<br/>python-telegram-bot"]
    Plot --> Plotly["plotly>=4.0"]
    Hyperopt --> Optuna["optuna, scipy,<br/>scikit-learn"]
    FreqAI --> ML["lightgbm, xgboost,<br/>tensorboard"]
    FreqAIRL --> RL["torch, gymnasium,<br/>stable-baselines3"]
```

**Sources:** [requirements-dev.txt:1-36](), [pyproject.toml:31-134]()

The project leverages `uv` for high-performance dependency management and virtual environment orchestration [pyproject.toml:229-236](). Optional feature sets (e.g., `freqai`, `hyperopt`) can be installed via extra tags defined in `[project.optional-dependencies]` [pyproject.toml:80-134]().

## Code Quality Tools

Freqtrade employs multiple automated code quality tools integrated via `pre-commit` hooks and CI checks to maintain a high standard for the codebase.

### Pre-commit Configuration

```mermaid
graph TB
    subgraph "Pre-commit Hooks"
        PreCommit[".pre-commit-config.yaml"]
        
        subgraph "Local Helpers"
            Schema["extract-config-json-schema<br/>Line 9"]
        end
        
        subgraph "Linters & Formatters"
            Ruff["ruff + ruff-format<br/>Line 32"]
        end
        
        subgraph "Type Checking"
            Mypy["mypy<br/>Line 17"]
        end
        
        subgraph "Security & Audit"
            Zizmor["zizmor<br/>GHA Security<br/>Line 72"]
            Codespell["codespell<br/>Line 64"]
        end
        
        PreCommit --> Schema
        PreCommit --> Ruff
        PreCommit --> Mypy
        PreCommit --> Zizmor
        PreCommit --> Codespell
    end
```

**Sources:** [.pre-commit-config.yaml:1-75](), [pyproject.toml:237-263]()

### Tool Configuration Details

| Tool | Purpose | Configuration | Key Settings |
|------|---------|---------------|--------------|
| **ruff** | Fast Python linter and formatter | [pyproject.toml:237-263]() | line-length=100, extends select: C90, B, F, E, W, UP, I, A, TID, YTT, S, PTH, RUF, ASYNC, NPY |
| **mypy** | Static type checker | [pyproject.toml:172-182]() | ignore_missing_imports=true, sqlalchemy plugin |
| **pytest** | Test framework | [pyproject.toml:158-170]() | asyncio_mode="auto", addopts="--dist loadscope" |

**Sources:** [pyproject.toml:158-263]()

## CI/CD Pipeline

The GitHub Actions workflow orchestrates testing, building, and deployment across multiple platforms and Python versions (3.11 to 3.14).

### CI Workflow Components

The main CI workflow `ci.yml` executes the following stages:
1.  **Installation**: Uses `astral-sh/setup-uv` to install dependencies from `requirements-dev.txt` [.github/workflows/ci.yml:53-75]().
2.  **Testing**: Runs `pytest` with `random-order` and `xdist` for parallel execution [.github/workflows/ci.yml:80-83]().
3.  **Validation**: Executes `freqtrade new-strategy`, `backtesting`, and `hyperopt` commands to ensure CLI functional integrity [.github/workflows/ci.yml:138-152]().
4.  **Linting**: Runs `ruff check`, `ruff format`, and `mypy` across the codebase [.github/workflows/ci.yml:153-165]().

**Sources:** [.github/workflows/ci.yml:1-191]()

### Docker Deployment

Freqtrade utilizes multi-architecture Docker builds to support `x64`, `arm64`, and `armv7l` (Raspberry Pi) platforms.

```mermaid
graph LR
    subgraph "Docker Build Pipeline"
        Trigger["ci.yml Success"]
        BuildX64["Deploy Docker x64<br/>ubuntu-22.04"]
        BuildARM["Deploy Docker ARM64<br/>ubuntu-24.04-arm"]
        BuildPi["Build ARMHF (v7)<br/>Dockerfile.armhf"]
    end
    
    Trigger --> BuildX64
    Trigger --> BuildARM
    BuildX64 --> BuildPi
    
    BuildX64 --> Hub["Docker Hub / GHCR"]
    BuildARM --> Hub
    BuildPi --> Hub
```

**Sources:** [.github/workflows/docker-build.yml:1-165](), [.github/workflows/docker-build.yml:166-205]()

The deployment process includes specialized images for plotting (`Dockerfile.plot`), FreqAI (`Dockerfile.freqai`), and Reinforcement Learning (`Dockerfile.freqai_rl`) [.github/workflows/docker-build.yml:128-137]().

## Automation and Maintenance

The repository includes several automated maintenance workflows:
- **Pre-commit Updates**: Automatically updates hook versions via `pre-commit-update.yml` [.github/workflows/pre-commit-update.yml:1-53]().
- **Type Stub Updates**: Synchronizes `mypy` type versions when `dependabot` updates packages [.github/workflows/pre-commit-types-update.yml:1-53]().
- **Exchange Data Updates**: Periodically updates Binance leverage tiers to keep the internal JSON database current [.github/workflows/binance-lev-tier-update.yml:1-58]().
- **Documentation**: Automatically builds and deploys documentation using `mike` for versioned docs [.github/workflows/deploy-docs.yml:1-65]().

---

