<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 8 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides comprehensive information for developers who want to contribute to the Mava codebase. It covers development environment setup, code quality tools, continuous integration, and contribution guidelines.

## Development Environment Setup

Setting up a development environment for Mava involves installing the necessary dependencies and tools to build, test, and contribute to the codebase.

### Local Development Setup

Mava recommends using [uv](https://github.com/astral-sh/uv) for package management in local development environments. This setup creates a virtual environment with all the required dependencies.

```bash
# Clone the repository
git clone https://github.com/instadeepai/Mava.git
cd Mava

# Create a virtual environment and install all dependencies using uv
uv sync

# Activate the virtual environment
source .venv/bin/activate
```

Alternatively, you can use pip to install the dependencies:

```bash
# Install in development mode
pip install -e .

# Install developer dependencies
pip install -e ".[dev]"
```

Note that JAX installation depends on your hardware accelerator. You should explicitly install the correct JAX version according to the [official installation guide](https://github.com/google/jax#installation).

Sources: [README.md:42-64](), [docs/DETAILED_INSTALL.md:1-36]()

### Docker Development Environment

For a more isolated development environment, you can use Docker:

```bash
# Build the docker image
make build

# Run a specific system within the Docker container
make run example=mava/systems/ppo/anakin/ff_ippo.py

# Or get a bash shell in the container
make bash
```

Sources: [Dockerfile:1-24](), [Makefile:1-21](), [docs/DETAILED_INSTALL.md:38-59]()

## Development Workflow

Here's a diagram illustrating the high-level development workflow for contributing to Mava:

```mermaid
flowchart TD
    subgraph "Setup"
        Clone["Clone Repository"]
        Install["Install Dependencies"]
        PreCommit["Install Pre-commit Hooks"]
    end

    subgraph "Development"
        Branch["Create Feature Branch"]
        Code["Write Code"]
        Format["Auto-formatting with Ruff"]
        Lint["Linting with Ruff"]
        Type["Type Checking with MyPy"]
        Test["Run Tests"]
    end

    subgraph "Contribution"
        Commit["Create Conventional Commits"]
        PR["Create Pull Request"]
        Review["Address Review Feedback"]
        Merge["Merge to develop"]
    end

    Clone --> Install
    Install --> PreCommit
    PreCommit --> Branch
    Branch --> Code
    Code --> Format
    Format --> Lint
    Lint --> Type
    Type --> Test
    Test --> Commit
    Commit --> PR
    PR --> Review
    Review --> Merge
```

Sources: [.pre-commit-config.yaml:1-62](), [README.md:152-153]()

### Code Style and Quality

Mava enforces code quality and consistency through several tools that run automatically as part of the pre-commit hooks:

#### Linting and Formatting with Ruff

Ruff is used for both linting and formatting Python code:

```bash
# To manually run ruff to check for issues
ruff check mava/

# To manually run ruff to format code
ruff format mava/
```

The Ruff configuration in the project specifies:
- Maximum line length of 100 characters
- Various linting rules (A, B, E, F, I, N, W, RUF, ANN)
- Some exceptions to these rules, like allowing lambdas to be assigned to variables

Sources: [.pre-commit-config.yaml:6-16](), [pyproject.toml:85-99]()

#### Static Type Checking with MyPy

MyPy is used for static type checking:

```bash
# To manually run type checking
python -m mypy mava/
```

The MyPy configuration specifies:
- Python 3.10 compatibility
- Disallowing untyped definitions
- Enabling strict equality checks
- Ignoring missing imports

Sources: [.pre-commit-config.yaml:35-42](), [pyproject.toml:77-84]()

#### Commit Message Linting

Commit messages are linted to follow the [Conventional Commits](https://www.conventionalcommits.org/) format using commitlint:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Common types include `feat`, `fix`, `docs`, `style`, `refactor`, `test`, and `chore`.

Sources: [.pre-commit-config.yaml:44-50](), [commitlint.config.js:1-4]()

#### License Headers

A license header is automatically inserted at the top of each Python file:

Sources: [.pre-commit-config.yaml:52-61]()

## Development Tools and Technologies

The following diagram illustrates the key development tools and technologies used in the Mava codebase:

```mermaid
graph TD
    subgraph "Core Technologies"
        JAX["JAX"]
        Flax["Flax"]
        Python["Python 3.10-3.12"]
    end

    subgraph "Development Tools"
        UV["uv - Package Manager"]
        PreCommit["Pre-commit"]
        Docker["Docker"]
        Make["Make"]
        Git["Git & GitHub"]
    end

    subgraph "Code Quality"
        Ruff["Ruff - Linter & Formatter"]
        MyPy["MyPy - Type Checker"]
        CommitLint["Commitlint"]
    end

    subgraph "CI/CD"
        GHActions["GitHub Actions"]
        CI["CI Workflow"]
        IntegrationTests["Integration Tests"]
    end

    JAX --> Flax
    Flax --> Mava
    Python --> Mava
    
    UV --> PreCommit
    PreCommit --> Ruff
    PreCommit --> MyPy
    PreCommit --> CommitLint
    
    Git --> GHActions
    GHActions --> CI
    GHActions --> IntegrationTests
    
    Docker --> Make
```

Sources: [pyproject.toml:1-99](), [.pre-commit-config.yaml:1-62](), [.github/workflows/ci.yaml:1-38]()

## Continuous Integration System

Mava uses GitHub Actions for continuous integration to automatically test and validate changes.

### CI Workflow

The main CI workflow runs on pull requests and performs the following steps:

1. Sets up Python environments (3.11 and 3.12)
2. Installs uv package manager
3. Installs project dependencies
4. Runs pre-commit hooks to check:
   - Code formatting with Ruff
   - Linting with Ruff
   - Type checking with MyPy
   - Commit message format
   - License headers

```mermaid
flowchart TD
    PR["Pull Request Created/Updated"]
    Setup["Setup Python Environment"]
    InstallUV["Install uv"]
    InstallDeps["Install Dependencies"]
    Linters["Run Linters"]
    Result["CI Result: Success/Failure"]
    
    PR --> Setup
    Setup --> InstallUV
    InstallUV --> InstallDeps
    InstallDeps --> Linters
    Linters --> Result
```

Sources: [.github/workflows/ci.yaml:1-38]()

### Integration Tests Workflow

A separate workflow runs integration tests on the `develop` branch:

1. Sets up Python environments (3.11 and 3.12)
2. Installs dependencies
3. Runs integration tests

This ensures that all changes integrated into the main development branch maintain compatibility with the rest of the codebase.

Sources: [.github/workflows/integration_tests.yaml:1-41]()

## Contributing Guidelines

To contribute to Mava, follow these steps:

1. **Fork the repository**: Create your own fork of the Mava repository on GitHub.

2. **Create a feature branch**: Create a branch for your feature or bugfix.

3. **Make your changes**: Implement your feature or bugfix while following the code style guidelines.

4. **Run pre-commit hooks**: Ensure all pre-commit hooks pass before committing your changes.
   ```bash
   pre-commit run --all-files
   ```

5. **Write conventional commits**: Follow the conventional commits format for your commit messages.

6. **Create a pull request**: Submit a pull request to the main repository's `develop` branch.

7. **Address feedback**: Respond to any feedback from code reviewers and make necessary changes.

The detailed contributing guidelines can be found in the CONTRIBUTING.md file in the docs directory.

Sources: [README.md:152-153]()

## Project Structure for Development

The following diagram illustrates the key directories and files relevant for developers:

```mermaid
graph TD
    Root["Mava Repository Root"]
    Mava["mava/ - Main Source Code"]
    Configs["mava/configs/ - Configuration Files"]
    Systems["mava/systems/ - Algorithm Implementations"]
    Utils["mava/utils/ - Utility Functions"]
    Wrappers["mava/wrappers/ - Environment Wrappers"]
    Tests["test/ - Test Cases"]
    Docs["docs/ - Documentation"]
    CI[".github/workflows/ - CI Configuration"]
    DevTools[".pre-commit-config.yaml, pyproject.toml\n- Development Tools Configuration"]
    
    Root --> Mava
    Root --> Tests
    Root --> Docs
    Root --> CI
    Root --> DevTools
    
    Mava --> Configs
    Mava --> Systems
    Mava --> Utils
    Mava --> Wrappers
```

Sources: [README.md:86-104]()

## Supported Python Versions

Mava officially supports Python 3.11 and 3.12, though it may work with Python 3.10 as well. The CI system tests against Python 3.11 and 3.12 to ensure compatibility.

Sources: [.github/workflows/ci.yaml:12-13](), [pyproject.toml:15-30]()

## Docker Configuration

The Dockerfile configures a containerized environment for Mava development and execution:

1. Uses Python 3.12 slim as the base image
2. Installs necessary system dependencies
3. Adds the uv package manager for Python dependency management
4. Installs Mava and its dependencies
5. Conditionally installs the CUDA version of JAX if requested

```mermaid
flowchart TD
    BaseImage["Python 3.12 Slim Base Image"]
    InstallSysDeps["Install System Dependencies\n(git, build-essential, etc.)"]
    AddUV["Add uv Package Manager"]
    CopyMava["Copy Mava Code"]
    InstallDeps["Install Dependencies"]
    ConditionalCUDA["Conditionally Install JAX[CUDA]"]
    FinalImage["Final Mava Docker Image"]
    
    BaseImage --> InstallSysDeps
    InstallSysDeps --> AddUV
    AddUV --> CopyMava
    CopyMava --> InstallDeps
    InstallDeps --> ConditionalCUDA
    ConditionalCUDA --> FinalImage
```

Sources: [Dockerfile:1-24]()

## Makefile Commands

The Makefile provides convenient commands for working with the Docker container:

- `make build`: Builds the Docker image, with CUDA support if available
- `make run example=path/to/example.py`: Runs a specific example in the Docker container
- `make bash`: Opens a bash shell in the Docker container

Sources: [Makefile:1-21]()

---

