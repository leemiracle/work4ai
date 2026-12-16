<!-- source: DeepWiki mcp.deepwiki.com · repo alufers/mitmproxy2swagger · page 6 Deployment and Distribution · fetched 2026-11-16 -->

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build_docker.yml](.github/workflows/build_docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)

</details>



This page documents how mitmproxy2swagger is packaged, released, and distributed to end users. It covers the release process, package distribution via PyPI, Docker image deployment, and the CI/CD pipeline that automates these processes. For information about installing and setting up mitmproxy2swagger, see [Installation and Setup](#2).

## Distribution Methods

mitmproxy2swagger is distributed through two primary methods:

1. **PyPI Package**: Users can install mitmproxy2swagger directly using pip
2. **Docker Image**: A containerized version is available through GitHub Container Registry

This dual distribution approach offers flexibility for different usage scenarios and environments.

```mermaid
flowchart TD
    subgraph "Source Code"
        A["mitmproxy2swagger Repository"]
    end
    
    subgraph "Distribution Channels"
        B["PyPI Package"]
        C["Docker Image"]
    end
    
    subgraph "Installation Methods"
        D["pip install mitmproxy2swagger"]
        E["docker run ghcr.io/alufers/mitmproxy2swagger"]
    end
    
    A -->|"Release Workflow"| B
    A -->|"Docker Workflow"| C
    B -->|"Python Install"| D
    C -->|"Container Run"| E
```

Sources: [.github/workflows/release.yml](), [.github/workflows/build_docker.yml](), [Dockerfile]()

## Release Process

The release process for mitmproxy2swagger is automated using GitHub Actions. New releases are initiated manually through a workflow dispatch trigger that allows specifying the type of version bump (patch, minor, major, etc.).

### Version Management

Version management follows semantic versioning principles, with version numbers tracked in the project's `pyproject.toml` file. The release workflow automatically bumps the version based on the specified release type.

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as "GitHub Actions"
    participant PyPI
    participant DockerRegistry as "GitHub Container Registry"
    
    Developer->>GitHub: Trigger release workflow
    Developer->>GitHub: Select release type (patch/minor/major)
    
    GitHub->>GitHub: Run tests and lint checks
    GitHub->>GitHub: Bump version in pyproject.toml
    GitHub->>GitHub: Build Python package
    GitHub->>GitHub: Commit changes & create tag
    GitHub->>GitHub: Push to master branch
    
    GitHub->>PyPI: Publish package to PyPI
    
    Note over GitHub,DockerRegistry: Docker image build triggered by push to master
    GitHub->>DockerRegistry: Build & push Docker image
```

Sources: [.github/workflows/release.yml:15-74]()

## PyPI Package Distribution

The Python package is built and published to PyPI using Poetry, which handles dependency management and packaging for Python projects.

### Package Building Process

1. The release workflow runs tests and linting to ensure code quality
2. Poetry bumps the version according to the specified release type
3. The package is built into distribution formats (wheel and source distribution)
4. The new version is published to PyPI using Poetry's publish command

```mermaid
flowchart LR
    A["poetry version $release-type"] --> B["poetry build"]
    B --> C["poetry publish"]
    C --> D["PyPI Repository"]
    D --> E["pip install mitmproxy2swagger"]
```

Sources: [.github/workflows/release.yml:45-74]()

## Docker Image Deployment

mitmproxy2swagger is containerized using a multi-stage Docker build process that creates a minimal and efficient image.

### Docker Image Structure

The Docker image is built using a two-stage process:

1. **Builder Stage**: Installs dependencies and builds the Python package
2. **Final Stage**: Creates a minimal runtime image with only necessary components

```mermaid
flowchart TD
    subgraph "Builder Stage"
        A["python:3.12-slim-bookworm"]
        B["Install Poetry"]
        C["Install Dependencies"]
        D["Build Package"]
    end
    
    subgraph "Final Stage"
        E["python:3.12-slim-bookworm"]
        F["Copy Virtual Environment"]
        G["Set ENTRYPOINT to mitmproxy2swagger"]
    end
    
    A --> B --> C --> D
    E --> F --> G
    D --> F
```

Sources: [Dockerfile:1-24]()

### Docker Build and Publication Process

The Docker image is automatically built and published to GitHub Container Registry (ghcr.io) whenever changes are pushed to the master branch.

```mermaid
flowchart LR
    A["Push to master branch"] --> B["build_docker.yml workflow"]
    B --> C["Build Docker image"]
    C --> D["Push to ghcr.io"]
    D --> E["ghcr.io/alufers/mitmproxy2swagger"]
```

Sources: [.github/workflows/build_docker.yml:3-46]()

## CI/CD Pipeline

The continuous integration and deployment pipeline for mitmproxy2swagger consists of several GitHub Actions workflows that automate testing, building, and releasing.

### GitHub Actions Workflows

Three primary workflows manage the CI/CD process:

1. **Python Tests**: Runs on pull requests and pushes to verify code quality
2. **Release Workflow**: Manually triggered to create and publish new releases
3. **Docker Build**: Automatically builds and pushes the Docker image on changes to master

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        A["Python Tests"]
        B["Release Workflow (release.yml)"]
        C["Docker Build (build_docker.yml)"]
    end
    
    subgraph "Triggers"
        D["Pull Requests"]
        E["Manual Workflow Dispatch"]
        F["Push to master"]
    end
    
    subgraph "Outputs"
        G["Test Results"]
        H["PyPI Package"]
        I["Docker Image"]
    end
    
    D --> A --> G
    E --> B --> H
    F --> C --> I
    B -->|"Triggers via push to master"| C
```

Sources: [.github/workflows/release.yml](), [.github/workflows/build_docker.yml]()

### Dependency Management in CI/CD

Dependencies in the CI/CD pipeline are managed in several ways:

1. **Poetry**: Primary dependency management for the Python package
2. **Dependabot**: Automatically checks for updates to dependencies and creates PRs
3. **Docker**: Manages containerized dependencies

Dependabot is configured to check for updates to both pip packages and GitHub Actions weekly, helping maintain up-to-date dependencies.

Sources: [.github/dependabot.yml:6-16]()

## Using the Distribution Methods

### Installing from PyPI

Users can install mitmproxy2swagger directly using pip:

```
pip install mitmproxy2swagger
```

After installation, the tool is available as a command-line utility:

```
mitmproxy2swagger --help
```

### Using the Docker Image

The Docker image provides a containerized environment with all dependencies pre-installed:

```
docker run --rm -v $(pwd):/app ghcr.io/alufers/mitmproxy2swagger <arguments>
```

The Docker image is configured with the following characteristics:

- Uses Python 3.12 on a slim Debian base
- Has the entry point set to the `mitmproxy2swagger` command
- Allows mounting volumes to access local files

Sources: [Dockerfile:16-24]()

## Release Cycle

The release cycle for mitmproxy2swagger follows these key steps:

1. Code changes are developed and tested locally
2. Changes are submitted via pull requests with automated tests
3. Approved changes are merged to master
4. New releases are created manually using the release workflow
5. The release workflow automatically publishes to PyPI and triggers a Docker image build

This process ensures quality control while maintaining a streamlined release process.

---

