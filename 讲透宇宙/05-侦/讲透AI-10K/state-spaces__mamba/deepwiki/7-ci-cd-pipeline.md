<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 7 CI/CD Pipeline · fetched 2026-11-19 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_for_ngc_images.sh](.github/scripts/check_for_ngc_images.sh)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)

</details>



This page provides a comprehensive overview of the automated build, test, and release infrastructure for the Mamba SSM package. The CI/CD system builds binary wheels for 160+ configuration combinations and supports both standard GitHub Actions runners and NVIDIA NGC container environments.

## Overview

The CI/CD system is triggered automatically when a Git tag matching pattern `v*` is pushed to the repository [.github/workflows/publish.yaml:10-13](). The pipeline consists of five main jobs defined in [.github/workflows/publish.yaml:15-152]():

| Job | Purpose | Outputs |
|-----|---------|---------|
| `setup_release` | Creates a new GitHub release with generated notes | `release-version` [.github/workflows/publish.yaml:16-31]() |
| `build_wheels` | Builds standard configuration wheels via `_build.yml` | Binary wheel artifacts [.github/workflows/publish.yaml:33-90]() |
| `check_for_ngc_images` | Discovers recent NVIDIA NGC container images | `images` (JSON array) [.github/workflows/publish.yaml:91-104]() |
| `build_ngc_wheels` | Builds wheels in NGC containers via `_build_in_container.yml` | Container-optimized wheels [.github/workflows/publish.yaml:105-119]() |
| `publish_package` | Builds and publishes source distribution (sdist) to PyPI | sdist on PyPI [.github/workflows/publish.yaml:120-152]() |

The system uses a reusable workflow pattern where `_build.yml` and `_build_in_container.yml` templates are called by `publish.yaml` with different matrix configurations.

### CI/CD Pipeline Flow

```mermaid
flowchart TD
    TagCreated["Git Tag Created (v*)"] -->|"on: push tags"| PublishWorkflow["publish.yaml"]
    
    PublishWorkflow --> SetupRelease["setup_release<br>(gh release create)"]
    PublishWorkflow --> CheckNGC["check_for_ngc_images<br>(check_for_ngc_images.sh)"]
    
    SetupRelease --> BuildWheels["build_wheels<br>(calls _build.yml)"]
    SetupRelease --> BuildNGCWheels["build_ngc_wheels<br>(calls _build_in_container.yml)"]
    CheckNGC --> BuildNGCWheels
    
    BuildWheels -->|"Matrix: 160+ configs"| StandardBuild["Standard Build<br>(ubuntu-22.04)"]
    BuildNGCWheels -->|"Matrix: ~7 NGC images"| ContainerBuild["NGC Container Build<br>(nvcr.io/nvidia/pytorch)"]
    
    StandardBuild -->|"build.sh"| WheelArtifacts["Binary Wheels"]
    ContainerBuild -->|"build.sh in container"| WheelArtifacts
    
    WheelArtifacts -->|"upload-release-asset@v1"| GitHubRelease["GitHub Releases"]
    
    BuildWheels --> PublishPackage["publish_package"]
    PublishPackage -->|"setup.py sdist"| SourceDist["Source Distribution"]
    SourceDist -->|"twine upload"| PyPI["PyPI Repository"]
```

Sources:
- [.github/workflows/publish.yaml:10-152]()

## Build Matrix Strategy

The `build_wheels` job uses a matrix strategy defined in [.github/workflows/publish.yaml:37-80]() to cover a vast array of environment combinations:

| Dimension | Values |
|-----------|--------|
| `os` | `ubuntu-22.04`, `ubuntu-22.04-arm` [.github/workflows/publish.yaml:42]() |
| `python-version` | `3.10`, `3.11`, `3.12`, `3.13` [.github/workflows/publish.yaml:43]() |
| `torch-version` | `2.6.0`, `2.7.1`, `2.8.0`, `2.9.1`, `2.10.0` [.github/workflows/publish.yaml:44]() |
| `cuda-version` | `11.8.0`, `12.9.1`, `13.0.1` [.github/workflows/publish.yaml:45]() |
| `cxx11_abi` | `FALSE`, `TRUE` [.github/workflows/publish.yaml:50]() |

The matrix includes complex exclusion logic to handle version incompatibilities (e.g., CUDA 11.8 not supported by PyTorch 2.8+) [.github/workflows/publish.yaml:51-80](). For more details, see [Build Matrix Strategy](#7.2).

## Reusable Workflow Architecture

The CI/CD system utilizes reusable workflow templates to maintain consistency across different build environments.

### _build.yml: Standard Builds
This template [.github/workflows/_build.yml:1-170]() handles the environment setup on standard GitHub runners. It dynamically determines the correct PyTorch wheel URL based on the requested CUDA version [.github/workflows/_build.yml:104-114]() and manages system resources like swap space [.github/workflows/_build.yml:77-82](). For more details, see [Build Workflow Architecture](#7.1).

### _build_in_container.yml: NGC Container Builds
This template manages builds within NVIDIA's PyTorch containers. It is triggered by the `build_ngc_wheels` job [.github/workflows/publish.yaml:113]().

### Workflow Association Diagram

```mermaid
flowchart LR
    subgraph "publish.yaml (Main Orchestrator)"
        Job1["build_wheels"]
        Job2["build_ngc_wheels"]
    end

    subgraph "Reusable Templates"
        Template1["_build.yml<br>(Standard Runner)"]
        Template2["_build_in_container.yml<br>(Docker Container)"]
    end

    Job1 -->|"uses"| Template1
    Job2 -->|"uses"| Template2

    Template1 --> Script["build.sh"]
    Template2 --> Script
```

Sources:
- [.github/workflows/publish.yaml:81]()
- [.github/workflows/publish.yaml:113]()
- [.github/workflows/_build.yml:1-170]()

## NGC Container Builds

The CI/CD pipeline includes specialized builds for NVIDIA NGC PyTorch container images. This ensures compatibility with NVIDIA's optimized ecosystem, which often uses the C++11 ABI.

### Dynamic NGC Image Discovery
The script `.github/scripts/check_for_ngc_images.sh` [.github/scripts/check_for_ngc_images.sh:1-65]() iterates through the last 7 months to find valid `nvcr.io/nvidia/pytorch` tags using `docker manifest inspect` [.github/scripts/check_for_ngc_images.sh:30](). These are passed as a JSON array to the build matrix [.github/workflows/publish.yaml:103](). For more details, see [NGC Container Builds](#7.3).

## Release and Publication

The final stage of the pipeline handles the distribution of artifacts.

- **GitHub Releases**: Binary wheels are uploaded as release assets using `actions/upload-release-asset@v1` [.github/workflows/_build.yml:162-169]().
- **PyPI Publication**: The `publish_package` job builds a source distribution (`sdist`) [.github/workflows/publish.yaml:144]() and uploads it to PyPI using `twine` [.github/workflows/publish.yaml:151](). To avoid compilation during sdist generation, `MAMBA_SKIP_CUDA_BUILD` is set to `TRUE` [.github/workflows/publish.yaml:142]().

For more details, see [Release and Publication](#7.4).

## Build Scripts and Optimization

The actual build execution is encapsulated in shell scripts to ensure reproducibility across local and CI environments.

- **build.sh**: The primary entry point for wheel generation, invoked by workflows [.github/workflows/_build.yml:140]().
- **Resource Management**: Workflows include steps to free up disk space by removing unnecessary tools like `.NET` and `CodeQL` [.github/workflows/_build.yml:73-75]() and setting up 10GB of swap space [.github/workflows/_build.yml:81]().
- **Version Pinning**: The build environment explicitly pins `setuptools==68.0.0` and `typing-extensions==4.12.2` to avoid compatibility issues with newer Python versions like 3.12 and 3.13 [.github/workflows/_build.yml:99-102]().

For more details, see [Build Scripts and Optimization](#7.5).

Sources:
- [.github/workflows/publish.yaml:140-152]()
- [.github/workflows/_build.yml:68-102]()
- [.github/scripts/check_for_ngc_images.sh:1-65]()

---

