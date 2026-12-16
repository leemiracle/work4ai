<!-- source: DeepWiki mcp.deepwiki.com · repo LibreTranslate/LibreTranslate · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/publish-package.yml](.github/workflows/publish-package.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRADEMARK.md](TRADEMARK.md)
- [VERSION](VERSION)
- [pyproject.toml](pyproject.toml)

</details>



This guide is designed for developers who want to contribute to the LibreTranslate project. It covers the development environment setup, workflow, testing procedures, and deployment methods. For information on adding new languages or language models, see [Adding New Languages](#7.2).

## Development Environment Setup

Setting up your development environment is the first step to contributing to LibreTranslate.

### Prerequisites

Before starting development, ensure you have the following prerequisites installed:

- Python 3.8 or higher
- cmake (for building dependencies)
- Git

For Debian/Ubuntu systems:
```bash
sudo apt-get install cmake
```

For Fedora/RHEL systems:
```bash
sudo dnf install cmake
```

### Getting Started

LibreTranslate uses [hatch](https://hatch.pypa.io) for dependency management and development workflow:

1. Install hatch:
```bash
pipx install hatch
```

2. Clone the repository:
```bash
git clone https://github.com/LibreTranslate/LibreTranslate.git
cd LibreTranslate
```

3. Start the development server:
```bash
hatch run dev --debug
```

This will automatically create a virtual environment, install dependencies, and start the application with debug mode enabled. You can access the application at http://localhost:5000.

Sources: [CONTRIBUTING.md:21-44]()

## Development Workflow

The LibreTranslate development workflow follows standard open-source practices with some project-specific tooling.

```mermaid
flowchart TD
    Start["Clone Repository"] --> Setup["Setup Environment with Hatch"]
    Setup --> Branch["Create Feature Branch"]
    Branch --> Develop["Make Code Changes"]
    Develop --> PreCommit["Pre-commit Hooks Run"]
    PreCommit --> Test["Run Tests"]
    Test -->|Pass| PR["Create Pull Request"]
    Test -->|Fail| Develop
    PR --> CITests["CI Tests Run on GitHub"]
    CITests -->|Pass| CodeReview["Code Review"]
    CITests -->|Fail| Develop
    CodeReview -->|Approved| Merge["Merge to Main"]
    CodeReview -->|Changes Requested| Develop
    Merge --> Release["New Release Tagged"]
    Release --> Publish["Automated Publishing"]
    Publish --> PyPI["PyPI Package"]
    Publish --> Docker["Docker Images"]
```

### Working with the Code

1. Create a new shell in the virtual environment:
```bash
hatch shell
```

2. Run the application from the shell:
```bash
libretranslate [args]
# Or
python main.py [args]
```

### Pre-commit Hooks

The project uses pre-commit hooks to ensure code quality. These are automatically installed when using hatch and run before each commit:

- Check for large files
- Validate TOML files
- Validate JSON files

You can bypass pre-commit checks if necessary with:
```bash
git commit --no-verify -m "Fix"
```

Sources: [CONTRIBUTING.md:45-56](), [.pre-commit-config.yaml:1-15]()

## Testing

LibreTranslate has a comprehensive test suite that should be run before submitting contributions.

### Running Tests Locally

Use the following command to run the test suite:

```bash
hatch run test
```

To display all `print()` statements for debugging:

```bash
hatch run test -s
```

To run tests across multiple Python versions:

```bash
hatch run all:test
```

If you need to clean your virtual environment:

```bash
hatch env prune
```

### Continuous Integration

The project uses GitHub Actions for continuous integration testing. Tests are automatically run on:
- Pull requests to the main branch
- Pushes to the main branch
- Manual triggers

The CI pipeline tests the code on Python 3.8, 3.9, and 3.10 to ensure compatibility.

```mermaid
flowchart TD
    PR["Pull Request/Push to Main"] --> RunTests["GitHub Action: Run Tests"]
    RunTests --> PythonTests["Python Tests Matrix"]
    RunTests --> DockerBuild["Docker Build Test"]
    PythonTests --> Python38["Python 3.8"]
    PythonTests --> Python39["Python 3.9"]
    PythonTests --> Python310["Python 3.10"]
    Python38 --> InstallDeps["Install Dependencies"]
    Python39 --> InstallDeps
    Python310 --> InstallDeps
    InstallDeps --> BuildLocales["Compile Locales"]
    BuildLocales --> PyTest["Run Pytest"]
    DockerBuild --> StandardBuild["Build Standard Image"]
    DockerBuild --> ModelsBuild["Build with Models"]
    PyTest -->|Success| Status["Update Status: Success"]
    PyTest -->|Failure| Status["Update Status: Failure"]
    StandardBuild --> Status
    ModelsBuild --> Status
```

Sources: [.github/workflows/run-tests.yml:1-50](), [CONTRIBUTING.md:57-82]()

## Building and Deployment

LibreTranslate can be built and deployed in several ways. This section covers the most common methods.

### Building with Docker

To build a Docker image:

```bash
docker build -f docker/Dockerfile [--build-arg with_models=true] -t libretranslate .
```

For offline environments, add the `--build-arg with_models=true` parameter to download language models during the build process.

To run the built image:

```bash
docker run -it -p 5000:5000 libretranslate [args]
```

Alternatively, use Docker Compose:

```bash
docker compose up -d --build
```

Notes on Docker deployment:
- Models are stored at `/home/libretranslate/.local/share` and `/home/libretranslate/.local/cache`
- Use volumes to persist models
- Use `--update-models` to update language models

```mermaid
flowchart TD
    Start["Start Docker Build"] --> StandardImage["Standard Build"]
    Start --> OfflineImage["Offline Build (with models)"]
    
    StandardImage --> BuildBase["Build Base Image"]
    OfflineImage --> BuildBase
    OfflineImage --> DownloadModels["Download Language Models"]
    
    BuildBase --> InstallDeps["Install Dependencies"]
    InstallDeps --> SetupApp["Setup Application"]
    DownloadModels --> SetupApp
    
    SetupApp --> FinalImage["Final Docker Image"]
    
    FinalImage --> RunContainer["Run Container"]
    RunContainer --> MountVolumes["Optional: Mount Volumes for Models"]
    RunContainer --> SetEnvVars["Set Environment Variables"]
    
    MountVolumes --> AppRunning["Running Application"]
    SetEnvVars --> AppRunning
```

### Kubernetes Deployment

LibreTranslate provides a Kubernetes deployment template in `k8s.yaml`. This template includes:
- ConfigMap for configuration
- Deployment specification
- Service definition
- Ingress configuration with TLS

Key configuration options in the Kubernetes deployment:
- Language selection via environment variables
- API key configuration
- Resource limits (memory and CPU)
- TLS configuration for secure access

Sources: [CONTRIBUTING.md:83-113](), [k8s.yaml:1-85]()

## Automated Publishing Workflow

LibreTranslate uses GitHub Actions to automate the publishing process for PyPI packages and Docker images.

### PyPI Package Publication

When a new release is created on GitHub, the following automated steps occur:

1. Tests are run to ensure the code is stable
2. Locales are compiled
3. The package is built
4. The package is published to PyPI

```mermaid
flowchart TD
    Release["GitHub Release Created"] --> RunTests["Run Tests"]
    RunTests -->|Pass| BuildPkg["Build Package"]
    BuildPkg --> CompileLocales["Compile Locales"]
    CompileLocales --> BuildDist["Build Distribution"]
    BuildDist --> PublishPyPI["Publish to PyPI"]
    RunTests -->|Fail| Abort["Abort Publication"]
```

### Docker Image Publication

Docker images are automatically built and published in these situations:
- Pushes to the main branch
- New version tags

The workflow builds and publishes:
- Standard images for multiple architectures (amd64, arm64)
- CUDA-enabled images for GPU support

```mermaid
flowchart TD
    Trigger["Push to Main/Tag"] --> SetupBuildx["Setup Docker Buildx"]
    SetupBuildx --> Login["Docker Hub Login"]
    Login --> GetVars["Get Version Variables"]
    GetVars --> BuildStandard["Build Standard Images"]
    BuildStandard --> PublishStandard["Publish Standard Images"]
    PublishStandard --> FreeDisk["Free Disk Space"]
    FreeDisk --> BuildCuda["Build CUDA Images"]
    BuildCuda --> PublishCuda["Publish CUDA Images"]
    
    subgraph "Standard Build"
    BuildStandard --> AMD64["AMD64 Architecture"]
    BuildStandard --> ARM64["ARM64 Architecture"]
    end
    
    subgraph "CUDA Build"
    BuildCuda --> CudaAMD64["CUDA AMD64 Build"]
    end
```

Sources: [.github/workflows/publish-package.yml:1-41](), [.github/workflows/publish-docker.yml:1-74]()

## Troubleshooting

### Externally Managed Environment

If you encounter an "externally-managed-environment" error while installing packages, your system's Python is likely managed by the operating system. Use a virtual environment to avoid conflicts:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[test]"
```

This prevents pip packages from conflicting with system packages.

Sources: [CONTRIBUTING.md:114-137]()

## Contribution Guidelines

When contributing to LibreTranslate, please follow these guidelines:

1. Create a feature branch for your changes
2. Ensure pre-commit hooks run successfully
3. Run the test suite to verify your changes
4. Submit a pull request with a clear description of changes
5. Respond to feedback during code review

For major changes, consider opening an issue first to discuss proposed changes.

---

