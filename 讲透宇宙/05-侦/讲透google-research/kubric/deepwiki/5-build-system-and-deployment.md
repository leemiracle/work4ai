<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/kubric · page 5 Build System and Deployment · fetched 2026-11-24 -->

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [Makefile](Makefile)
- [docker/Blender.Dockerfile](docker/Blender.Dockerfile)
- [docker/Kubruntu.Dockerfile](docker/Kubruntu.Dockerfile)
- [docker/KubruntuDev.Dockerfile](docker/KubruntuDev.Dockerfile)
- [docker/cycles_free_patch.txt](docker/cycles_free_patch.txt)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes Kubric's build system, deployment infrastructure, and release processes. It covers the Docker-based containerization, package building mechanisms, and continuous integration/delivery pipelines used to distribute Kubric. For detailed information about the core architecture of Kubric, see [Core Architecture](#2), and for how to use Kubric containers in practice, see [Examples and Tutorials](#6).

## Build System Overview

Kubric uses a layered build system based on Docker containers, with integrated CI/CD processes that automate package deployment to PyPI. The system consists of three primary components:

1. **Docker containerization** - Provides consistent development and execution environments
2. **Package building process** - Creates distributable Python packages
3. **Continuous integration workflows** - Automates testing and deployment

### Build and Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Images"
        blender["Blender Image
        (Base with Blender)"]
        kubruntu["Kubruntu Image
        (Base + Kubric)"]
        kubruntudev["KubruntuDev Image
        (Development Environment)"]
        
        blender --> kubruntu
        blender --> kubruntudev
    end
    
    subgraph "Build Process"
        make["Makefile Targets"]
        setuppy["setup.py
        Version Management"]
        dist["Python Package
        (Source/Wheel)"]
        
        make --> setuppy
        setuppy --> dist
        dist --> kubruntu
    end
    
    subgraph "Release Process"
        tag["Git Tagging"]
        actions["GitHub Actions"]
        pypi["PyPI Release"]
        docker_hub["Docker Hub"]
        
        tag --> actions
        actions --> pypi
        make --> docker_hub
    end
    
    setuppy -.-> actions
    make --> blender
    make --> kubruntu
    make --> kubruntudev
    make --> docker_hub
```

Sources: [Makefile:14-36](), [docker/Blender.Dockerfile](), [docker/Kubruntu.Dockerfile](), [docker/KubruntuDev.Dockerfile](), [setup.py:15-56](), [.github/workflows/pypi.yml]()

## Docker Containerization

Kubric uses a three-tiered approach to Docker containerization, with each layer building on the previous one:

```mermaid
flowchart LR
    subgraph "Container Hierarchy"
        direction TB
        blender["Blender
        Base image with Blender compiled from source"]
        kubruntu["Kubruntu 
        Production-ready image with Kubric installed"]
        kubruntudev["KubruntuDev
        Development environment with test tools"]
        
        blender --> kubruntu
        blender --> kubruntudev
    end
```

Sources: [docker/Blender.Dockerfile](), [docker/Kubruntu.Dockerfile](), [docker/KubruntuDev.Dockerfile]()

### Container Types and Their Purposes

| Container Name | Purpose | Key Features | When to Use |
|----------------|---------|--------------|------------|
| Blender | Base image with Blender | Compiled Blender with Python integration | As a base for other images |
| Kubruntu | Production environment | Pre-installed Kubric package | Running examples and generating datasets |
| KubruntuDev | Development environment | Live code editing, testing tools | Local development and testing |

### Blender Image

The Blender image is a multi-stage build that:

1. Compiles Blender from source with Python support in the first stage
2. Creates a minimal runtime environment in the second stage
3. Applies patches to fix known issues (e.g., cycle free patch)

Sources: [docker/Blender.Dockerfile:1-124](), [docker/cycles_free_patch.txt]()

### Kubruntu Image

The Kubruntu image:
- Builds on top of the Blender base image
- Installs Python dependencies from requirements files
- Installs the Kubric wheel package
- Is designed for production use

Sources: [docker/Kubruntu.Dockerfile:1-34]()

### KubruntuDev Image

The KubruntuDev image:
- Is designed for development rather than production
- Includes additional dependencies for testing and documentation
- Sets up Python path to allow importing Kubric without installation
- Allows mounting the host directory for live code editing

Sources: [docker/KubruntuDev.Dockerfile:1-46]()

## Building and Packaging

Kubric uses a combination of Makefile targets and Python's setuptools to build and package the library.

### Make Targets

The Makefile provides a comprehensive set of targets for building, testing, and deploying:

```mermaid
flowchart TD
    subgraph "Main Targets"
        dist["dist
        Build Python packages"]
        blender["blender
        Build Blender image"]
        kubruntu["kubruntu
        Build Kubruntu image"]
        kubruntudev["kubruntudev
        Build KubruntuDev image"]
        push["*/push
        Push images to Docker Hub"]
        
        blender --> kubruntu
        dist --> kubruntu
        blender --> kubruntudev
    end
    
    subgraph "Development Targets"
        docs["docs
        Build documentation"]
        examples["examples/*
        Run example scripts"]
        pytest["pytest
        Run tests"]
        pylint["pylint
        Run linter"]
    end
    
    subgraph "Release Targets"
        tag["tag
        Create git tag for release"]
        pypi_test["pypi_test/*
        Test PyPI deployment"]
        clean["clean
        Clean build artifacts"]
    end
```

Sources: [Makefile:15-126]()

### Package Versioning

Kubric uses a flexible versioning scheme managed in `setup.py`:

1. **Tagged releases** - Use explicit version tags (v1.2.3)
2. **Nightly builds** - Use date-based versions (YYYY.MM.DD)
3. **Development builds** - Use timestamp-based versions (YYYY.MM.DD.HH.MM.SS)

The version is dynamically updated in the `__init__.py` file during build and reverted after.

Sources: [setup.py:15-56](), [setup.py:98-99]()

### Building the Python Package

The package building process:
1. Determines the version based on arguments or defaults
2. Updates the version in the source code
3. Builds source and wheel distributions
4. Reverts the version in the source code

Sources: [setup.py:72-96](), [Makefile:18-20]()

## Continuous Integration and Deployment

Kubric uses GitHub Actions for automated CI/CD processes:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        tag_push["Git Tag Push"]
        schedule["Daily Schedule
        (00:30 UTC)"]
        
        pypi_workflow["pypi.yml
        Release Deployment"]
        nightly_workflow["nightly.yml
        Nightly Build"]
        
        tag_push --> pypi_workflow
        schedule --> nightly_workflow
        
        pypi_workflow --> pypi["PyPI
        (kubric)"]
        nightly_workflow --> pypi_nightly["PyPI
        (kubric-nightly)"]
    end
```

Sources: [.github/workflows/pypi.yml](), [.github/workflows/nightly.yml]()

### PyPI Release Workflow

The `pypi.yml` workflow is triggered when a new tag is pushed:
1. Checks out the repository
2. Sets up Python
3. Installs packaging dependencies
4. Extracts the version from the tag
5. Builds the package with the tag version
6. Uploads to PyPI

Sources: [.github/workflows/pypi.yml:1-44]()

### Nightly Build Workflow

The `nightly.yml` workflow runs daily at 00:30 UTC:
1. Checks out the repository
2. Sets up Python
3. Installs packaging dependencies
4. Builds the package with the date-based nightly version
5. Uploads to PyPI as `kubric-nightly`

Sources: [.github/workflows/nightly.yml:1-34]()

## Release Process

The release process involves:

1. Creating a git tag with the `make tag` command
2. Pushing the tag to GitHub
3. GitHub Actions automatically building and publishing the package

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "Makefile"
    participant Git as "Git Repository"
    participant GH as "GitHub Actions"
    participant PyPI as "PyPI"
    
    Dev->>Make: make tag
    Make->>Dev: Prompt for commit, tag name, description
    Dev->>Make: Provide details
    Make->>Git: Create and push tag
    Git->>GH: Trigger workflow on tag
    GH->>GH: Build package with tag version
    GH->>PyPI: Upload package
```

Sources: [Makefile:108-115](), [.github/workflows/pypi.yml:3-6]()

### Manual PyPI Release Testing

For testing purposes, Kubric provides targets to publish to the PyPI test server:
1. `make pypi_test/write` - Builds and uploads to test.pypi.org
2. `make pypi_test/read` - Tests installing the package from test.pypi.org

Sources: [Makefile:92-106]()

## Local Development Environment

The KubruntuDev container provides a consistent environment for development:

```mermaid
flowchart LR
    subgraph "Host System"
        workspace["Local Code Directory"]
        cmd["Terminal"]
    end
    
    subgraph "Docker Container"
        mount["/workspace Mount Point"]
        bash["Interactive Bash"]
        python["Python Environment"]
        tools["Dev Tools
        - pytest
        - pylint
        - sphinx"]
    end
    
    cmd -->|"make kubruntudev/bash"| bash
    workspace -->|"Volume Mount"| mount
    mount -->|"PYTHONPATH"| python
    python --> tools
```

Sources: [Makefile:38-39](), [docker/KubruntuDev.Dockerfile:1-46]()

### Running Tests and Checks

Development tasks are simplified through Make targets:
- `make pytest TEST=test/path` - Run specific tests
- `make pylint TARGET=path` - Run linting on specific paths
- `make docs` - Build documentation
- `make docs_server` - Serve documentation locally

Sources: [Makefile:77-82](), [Makefile:84-89](), [Makefile:42-47]()

### Running Examples

Examples can be run within the Docker environment:
- `make examples/helloworld` - Runs the Hello World example
- `make examples/simulator` - Runs the simulator example
- `make examples/shapenet` - Runs the ShapeNet integration example

Sources: [Makefile:50-63]()

## Docker Image Publishing

Docker images are published to Docker Hub under the `kubricdockerhub` organization:

1. Images are built with the respective Make targets
2. Images are pushed with the corresponding `*/push` targets
3. GitHub Actions automates this process on pushes to the main branch

Sources: [Makefile:29-35]()

---

