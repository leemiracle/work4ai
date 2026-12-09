<!-- source: DeepWiki mcp.deepwiki.com · repo deezer/spleeter · page 5 Development and Deployment · fetched 2026-12-09 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page provides technical documentation for developers who want to contribute to Spleeter or deploy it in different environments. It covers the development environment setup, contribution process, and deployment options including Python packages and Docker containers. For specific contribution guidelines, see [Contributing Guidelines](#5.1). For detailed Docker deployment information, see [Docker Deployment](#5.2), and for Conda packaging specifics, see [Conda Packaging](#5.3).

## Development Environment Setup

Spleeter uses Poetry for dependency management and packaging. This section outlines how to set up a proper development environment.

### Setting Up with Poetry

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Poetry"]
    B --> C["Install Dependencies with poetry install"]
    C --> D["Run Tests with poetry run pytest"]
    D --> E["Make Changes to Codebase"]
    E --> F["Format Code with Black/iSort"]
    F --> G["Run Tests Again"]
    G -- "Tests Pass" --> H["Create Pull Request"]
```

To set up your development environment:

1. Clone the repository and navigate to the project directory
2. Install Poetry if you don't have it already
3. Install dependencies using Poetry
4. Run tests to verify your setup

```bash
# Clone the repository
git clone https://github.com/deezer/spleeter
cd spleeter

# Install Poetry (if not already installed)
pip install poetry

# Install all dependencies including development dependencies
poetry install

# Run tests to verify setup
poetry run pytest tests/
```

The project configuration is defined in `pyproject.toml`, which specifies the supported Python versions (3.8-3.11) and all required dependencies.

Sources: [pyproject.toml:1-46](), [.github/CONTRIBUTING.md:12-27]()

### Dependencies

Spleeter has the following key dependencies:

| Category | Dependencies |
|----------|--------------|
| Core | tensorflow (2.12.1), numpy, pandas |
| Audio Processing | ffmpeg-python, norbert |
| CLI | typer |
| HTTP | httpx (with HTTP/2 support) |
| Development | pytest, black, isort, flake8, mypy |

Sources: [pyproject.toml:47-68]()

## Contributing to Spleeter

This section outlines the process for contributing to Spleeter, from forking to submitting a pull request.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Format Code"]
    F --> G["Push Changes"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I -- "Approved" --> J["Merged"]
    I -- "Changes Requested" --> D
```

### Contribution Workflow

1. Fork the Spleeter repository on GitHub
2. Clone your fork and set up the development environment
3. Create a branch for your changes
4. Make your changes and add tests if necessary
5. Ensure code is formatted properly and tests pass
6. Submit a pull request

Before submitting a PR, run:

```bash
# Run the test suite
poetry run pytest tests/

# Format code according to project standards
poetry run black spleeter
poetry run isort spleeter
```

The project enforces code quality through automated checks in the CI pipeline. All code must pass formatting with Black and import sorting with isort.

Sources: [.github/CONTRIBUTING.md:1-41](), [.github/PULL_REQUEST_TEMPLATE.md:1-22](), [.flake8:1-3]()

## Deployment Options

Spleeter offers multiple deployment options to suit different use cases and environments.

```mermaid
flowchart TD
    A["Spleeter Deployment Options"] --> B["PyPI Package"]
    A --> C["Docker Images"]
    A --> D["Conda Package"]
    
    C --> E["CPU Images"]
    C --> F["GPU Images"]
    
    E --> G["Base Image deezer/spleeter:3.8"]
    F --> H["Base Image deezer/spleeter-gpu:3.8"]
    
    G --> I["deezer/spleeter:3.8-2stems"]
    G --> J["deezer/spleeter:3.8-4stems"]
    G --> K["deezer/spleeter:3.8-5stems"]
    
    H --> L["deezer/spleeter-gpu:3.8-2stems"]
    H --> M["deezer/spleeter-gpu:3.8-4stems"]
    H --> N["deezer/spleeter-gpu:3.8-5stems"]
    
    B --> O["pip install spleeter"]
    D --> P["conda install -c conda-forge spleeter"]
```

### PyPI Package

Spleeter is available on PyPI and can be installed with pip:

```bash
pip install spleeter
```

The PyPI package includes the core Spleeter code but not the pre-trained models, which are downloaded automatically on first use.

Deployment to PyPI is handled by the GitHub Actions workflow defined in `.github/workflows/pypi.yml`. This automated process builds and publishes the package when triggered.

Sources: [.github/workflows/pypi.yml:1-24](), [pyproject.toml:1-10]()

### Docker Deployment

Spleeter provides a comprehensive set of Docker images for different use cases:

1. Base CPU and GPU images
2. Model-specific images with pre-downloaded models (2stems, 4stems, 5stems)
3. Conda-based images

```mermaid
flowchart TD
    subgraph "Docker Image Build Process"
        A["Base Images"] --> B["python:3.6/3.7/3.8"]
        A --> C["CUDA Base Images"]
        
        B --> D["deezer/spleeter:3.x"]
        C --> E["deezer/spleeter-gpu:3.x"]
        
        D --> F["Model Images"]
        E --> G["GPU Model Images"]
        
        F --> H["deezer/spleeter:3.x-2stems"]
        F --> I["deezer/spleeter:3.x-4stems"]
        F --> J["deezer/spleeter:3.x-5stems"]
        
        G --> K["deezer/spleeter-gpu:3.x-2stems"]
        G --> L["deezer/spleeter-gpu:3.x-4stems"]
        G --> M["deezer/spleeter-gpu:3.x-5stems"]
    end
```

Docker images are built and published to Docker Hub using the GitHub Actions workflow defined in `.github/workflows/docker.yml`. The workflow creates several types of images to suit different needs:

1. **Base images**: General-purpose Spleeter installations
2. **Pre-trained model images**: Include downloaded models for immediate use
3. **GPU-enabled images**: Optimized for GPU acceleration

These images are organized in a hierarchical structure, with specialized images building upon base images.

Sources: [.github/workflows/docker.yml:1-127]()

### Conda Packaging

Spleeter is also available as a Conda package, which can be installed with:

```bash
conda install -c conda-forge spleeter
```

This is useful for environments where Conda is the preferred package manager.

Sources: [.github/workflows/docker.yml:66-95]()

## CI/CD Pipeline

Spleeter uses GitHub Actions for continuous integration and deployment. This section describes the automated workflows for building, testing, and deploying Spleeter.

```mermaid
flowchart TD
    A["GitHub Repository"] --> B["Code Changes/PR"]
    A --> C["Manual Deployment Trigger"]
    
    B --> D["Run Tests"]
    D --> E["Code Quality Checks"]
    E -- "Checks Pass" --> F["Merge to Main"]
    
    C --> G["PyPI Workflow"]
    C --> H["Docker Workflow"]
    
    G --> I["Build Python Package"]
    I --> J["Publish to PyPI"]
    
    H --> K["Build Docker Images"]
    K --> L["Test Images"]
    L --> M["Push to Docker Hub"]
    
    subgraph "Testing Workflow"
        D
        E
    end
    
    subgraph "Deployment Workflows"
        G
        H
        I
        J
        K
        L
        M
    end
```

### PyPI Workflow

The PyPI workflow (`pypi.yml`) is triggered manually and performs these steps:

1. Set up Python environment
2. Install Poetry
3. Configure Poetry with PyPI credentials
4. Build the package
5. Publish to PyPI

Sources: [.github/workflows/pypi.yml:1-24]()

### Docker Workflow

The Docker workflow (`docker.yml`) builds and publishes several types of Docker images:

1. **Base CUDA images**: `deezer/python-cuda-10-1:3.x`
2. **Spleeter images**:
   - CPU versions: `deezer/spleeter:3.x`
   - GPU versions: `deezer/spleeter-gpu:3.x`
3. **Conda-based images**: `deezer/spleeter:conda` and `deezer/spleeter-gpu:conda`
4. **Model-specific images**: Images with pre-downloaded models (2stems, 4stems, 5stems)

The workflow includes testing to ensure each image functions correctly before publishing.

Sources: [.github/workflows/docker.yml:1-127]()

## Version Management

Spleeter follows semantic versioning. The version history is documented in `CHANGELOG.md`. Key version changes include:

| Version | Major Changes |
|---------|--------------|
| 2.4.2 | Dependency upgrades, Python 3.11 support added, Python 3.7 support dropped |
| 2.3.0 | TensorFlow 2.5 support, Python 3.9 support, `Separator` class destructor removed |
| 2.1.0 | Transition to Typer for CLI, Poetry for build system, deprecated `-i` option |
| 2.0.0 | TensorFlow 2 compatibility, Python 3.8 support |

Version updates typically involve:
1. Updating the version in `pyproject.toml`
2. Adding an entry to `CHANGELOG.md`
3. Creating a GitHub release
4. Triggering deployment workflows

Sources: [CHANGELOG.md:1-107](), [pyproject.toml:1-3]()

## Issue Reporting

When encountering issues with Spleeter, follow these guidelines for reporting:

1. Check if a similar issue already exists
2. Ensure the issue is related to Spleeter itself, not a derivative product
3. Provide detailed steps to reproduce
4. Include environment information (OS, installation type, hardware)
5. Use the issue template provided in the repository

Sources: [.github/ISSUE_TEMPLATE/bug.md:1-45]()

---

