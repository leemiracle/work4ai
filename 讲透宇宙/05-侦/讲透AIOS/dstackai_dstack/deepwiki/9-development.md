<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 9 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [contributing/ARCHITECTURE.md](contributing/ARCHITECTURE.md)
- [contributing/BACKENDS.md](contributing/BACKENDS.md)
- [contributing/DEVELOPMENT.md](contributing/DEVELOPMENT.md)
- [contributing/FRONTEND.md](contributing/FRONTEND.md)
- [contributing/LOCKING.md](contributing/LOCKING.md)
- [contributing/MIGRATIONS.md](contributing/MIGRATIONS.md)
- [contributing/RELEASE.md](contributing/RELEASE.md)
- [contributing/RUNS-AND-JOBS.md](contributing/RUNS-AND-JOBS.md)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/base/README.md](docker/base/README.md)
- [docker/server/README.md](docker/server/README.md)
- [docker/server/docker-compose.yml](docker/server/docker-compose.yml)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [src/dstack/_internal/server/services/placement.py](src/dstack/_internal/server/services/placement.py)
- [src/dstack/version.py](src/dstack/version.py)

</details>



This page provides comprehensive information for developers who want to contribute to the `dstack` project. It covers building, testing, and understanding the CI/CD infrastructure that powers the project.

For deep dives into specific areas, see the child pages:
- **[Build System](#9.1)** — Details on building Python packages, Go binaries, and Docker images.
- **[CI/CD Pipeline](#9.2)** — Explanation of GitHub Actions workflows and artifact management.
- **[Testing](#9.3)** — Comprehensive guide to the Python and Go test suites.
- **[Documentation System](#9.4)** — How the MkDocs-based documentation is structured and generated.
- **[Release Process](#9.5)** — The lifecycle of a release from versioning to publication.

## Development Environment Setup

Setting up the development environment involves cloning the repository, installing required dependencies, and configuring the necessary tools.

### Prerequisites

Before setting up the development environment, ensure you have:
- **Python 3.11+**: The primary language for the server and CLI.
- **Go 1.23.0+**: Used for the `runner` and `shim` components.
- **Node.js & npm**: Required for building the React-based Web UI.
- **uv**: The recommended package manager for Python dependencies.

### Setup Steps

1.  **Clone the repository**:
    ```shell
    git clone https://github.com/dstackai/dstack
    cd dstack
    ```
2.  **Install uv**:
    ```shell
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```
3.  **Install dependencies**:
    Install `dstack` with all extras and development dependencies using `uv sync` [CONTRIBUTING.md:19-21]().
    ```shell
    uv sync --all-extras
    ```
4.  **Install pre-commits**:
    `dstack` uses `ruff` for formatting and linting [CONTRIBUTING.md:42-47]().
    ```shell
    uv run pre-commit install
    ```

Sources: [CONTRIBUTING.md:1-75](), [.github/workflows/release.yml:18-24]()

## Repository Structure

The following diagram maps the logical components to their locations in the codebase.

### Codebase Entity Map
```mermaid
graph TD
    subgraph "Python Core (src/dstack/_internal)"
        Server["server/"]
        CoreModels["core/models/"]
        Backends["core/backends/"]
        Services["server/services/"]
    end

    subgraph "Execution Layer (runner/)"
        RunnerBin["cmd/runner/"]
        ShimBin["cmd/shim/"]
    end

    subgraph "Frontend (frontend/)"
        WebUI["src/"]
    end

    subgraph "Infrastructure"
        Workflows[".github/workflows/"]
        Docker["docker/"]
    end

    Server --- Services
    Services --- CoreModels
    Backends --- CoreModels
    RunnerBin -.-> ShimBin
```
Sources: [contributing/BACKENDS.md:106-112](), [.github/workflows/release.yml:84-85]()

## Building and Testing

### Python and Server
The server and CLI are tested using `pytest`. By default, tests use SQLite, but Postgres can be tested using the `--runpostgres` flag [CONTRIBUTING.md:59-64]().
*   **Run tests**: `uv run pytest src/tests` [CONTRIBUTING.md:55-57]().
*   **Linting**: `uv run ruff check --fix` [CONTRIBUTING.md:44-44]().

### Execution Layer (Go)
The `runner` and `shim` are Go binaries. The build process is handled in CI via `build-artifacts.yml` and `release.yml`.
*   **Runner**: Manages job execution inside the container.
*   **Shim**: Manages the container lifecycle on the host.

### Database Migrations
`dstack` uses **Alembic** for database migrations [contributing/MIGRATIONS.md:3-5](). Developers must follow the "expand and contract" pattern to maintain compatibility with multi-replica server deployments [contributing/MIGRATIONS.md:16-19]().

Sources: [CONTRIBUTING.md:49-64](), [contributing/MIGRATIONS.md:1-20]()

## CI/CD and Release

The project uses GitHub Actions to automate testing and distribution.

### Workflow Pipeline
```mermaid
graph LR
    Push["git push"] --> Build["build.yml"]
    Tag["git tag"] --> Release["release.yml"]
    
    subgraph "build.yml (Test Build)"
        TestPy["pytest"]
        TestGo["go test"]
        Artifacts["build-artifacts.yml"]
    end
    
    subgraph "release.yml (Production)"
        PyPI["uv publish"]
        Docker["DockerHub Upload"]
        S3["S3 Artifacts"]
    end

    Build --> Artifacts
    Release --> PyPI
    PyPI --> Docker
```
Sources: [.github/workflows/build.yml:1-33](), [.github/workflows/release.yml:51-70]()

### Key Release Artifacts
- **PyPI**: The `dstack` Python package [release.yml:67-69]().
- **DockerHub**: Multi-arch images (`linux/amd64`, `linux/arm64`) for the server [release.yml:101-102]().
- **S3**: Pre-built binaries for the `runner` and `shim`.

## Documentation

The documentation is built using **MkDocs** [build.yml:65-70](). The site includes the React landing page, MkDocs documentation, and the blog [.github/workflows/docs.yaml:3-4]().

Sources: [.github/workflows/build.yml:65-70](), [.github/workflows/docs.yaml:1-30]()

## Contributing Guidelines

1.  **AI Disclosure**: Any use of AI assistance (e.g., Claude, ChatGPT) must be disclosed in the PR description [CONTRIBUTING.md:5-16]().
2.  **Feature Proposals**: For non-trivial changes, create an issue to discuss the proposal before submitting a PR [CONTRIBUTING.md:36-38]().
3.  **Backends**: Adding a new cloud provider requires updates to both `gpuhunt` and the `dstack` backend modules [contributing/BACKENDS.md:7-9]().

Sources: [CONTRIBUTING.md:5-39](), [contributing/BACKENDS.md:1-9]()

---

