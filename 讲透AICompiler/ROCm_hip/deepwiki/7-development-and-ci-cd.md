<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 7 Development and CI/CD · fetched 2026-11-17 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/Jenkinsfile](.jenkins/Jenkinsfile)
- [CODEOWNERS](CODEOWNERS)
- [Jenkinsfile](Jenkinsfile)
- [docker/dockerfile-build-ubuntu-16.04](docker/dockerfile-build-ubuntu-16.04)
- [docker/dockerfile-hip-ubuntu-16.04](docker/dockerfile-hip-ubuntu-16.04)
- [install.sh](install.sh)

</details>



This document provides a technical overview of the development infrastructure and Continuous Integration/Continuous Deployment (CI/CD) pipelines used in the HIP project. It covers the build environments, testing frameworks, and validation workflows that ensure code quality across both AMD and NVIDIA platforms.

For detailed information on specific areas, see the following child pages:
- [Testing Infrastructure](#7.1) — Organization of the Catch2-based test suite and `ctest` execution.
- [CI/CD Pipelines](#7.2) — Modern Jenkins pipelines, legacy Docker workflows, and GitHub Actions.
- [Documentation System](#7.3) — Documentation generation via Doxygen and Sphinx.

## Development Workflow

The HIP project follows a standardized development workflow based on Git. Contributions are validated through a series of automated checks before merging into the main branches.

```mermaid
flowchart TD
    A["Developer Workspace"] -->|"git push"| B["GitHub Pull Request"]
    B --> C{"Automated Validation"}
    
    subgraph "Validation Hooks"
        C1["PR Title Check"]
        C2["PR Description Check"]
        C3["Keyword Checker"]
        C4["Clang Format"]
    end
    
    C --> C1 & C2 & C3 & C4
    C1 & C2 & C3 & C4 --> D{"Jenkins CI"}
    
    D --> E["AMD Backend Build/Test"]
    D --> F["NVIDIA Backend Build/Test"]
    
    E & F -->|"Approval"| G["Merge to amd-staging"]
```

Sources: [.github/workflows/pr-title-validate.yml](), [.github/workflows/validate-pr-description.yml](), [.jenkins/Jenkinsfile]()

### Pull Request Validation
Every Pull Request (PR) must adhere to specific formatting rules:
- **PR Titles and Commits**: Must start with a Jira ticket ID (e.g., `SWDEV-<num>`) [.github/workflows/pr-title-validate.yml:16-18]().
- **PR Description**: Validated by a Python script `validate_pr_description.py` to ensure sections are not empty and checklists are properly utilized [.github/scripts/validate_pr_description.py:22-30]().
- **Code Style**: Enforced via `clang-format` through the `.github/hooks/clang-format-check.sh` script [.github/workflows/clang-format.yml:21-22]().

## CI/CD Pipeline Infrastructure

HIP utilizes two distinct Jenkins pipeline architectures to manage cross-platform validation and packaging.

### Modern Backend Testing Pipeline
The modern pipeline, defined in `.jenkins/Jenkinsfile`, focuses on functional testing across different hardware backends. It clones the core `hip` repository along with its dependencies: `hip-tests`, `clr` (Compute Language Runtime), and `hipcc` [.jenkins/Jenkinsfile:6-32]().

```mermaid
flowchart LR
    subgraph "Workspace Preparation"
        A["hip (HIP_DIR)"]
        B["hip-tests (HIP_TESTS_DIR)"]
        C["clr (CLR_DIR)"]
        D["hipcc (HIPCC_DIR)"]
    end

    A & B & C & D --> E["Stage: BUILD HIP"]
    E --> F["Stage: BUILD HIP TESTS"]
    F --> G["Stage: TEST"]

    subgraph "Execution Nodes"
        G1["hip-amd-gfx908-ubu2004"]
        G2["hip-nvidia-rtx5000-ubu2004"]
    end

    G --> G1 & G2
```

Sources: [.jenkins/Jenkinsfile:1-33](), [.jenkins/Jenkinsfile:95-110]()

### Legacy Packaging Pipeline
The legacy `Jenkinsfile` in the root directory manages the creation of Docker-based build environments and the generation of system packages (DEB/RPM). It leverages Dockerfiles like `dockerfile-build-ubuntu-16.04` to ensure a consistent environment [Jenkinsfile:128-144]().

## Build and Test Execution

The CI system automates the configuration of HIP using CMake, targeting either the AMD or NVIDIA platform based on the node label.

| Platform | CMake Flag | Build Tool | Test Runner |
| :--- | :--- | :--- | :--- |
| **AMD** | `-DHIP_PLATFORM=amd` | `make` | `ctest` |
| **NVIDIA** | `-DHIP_PLATFORM=nvidia` | `make` | `ctest` |

In the modern pipeline, the build is performed within the `clr` (Compute Language Runtime) directory, which integrates the HIP common headers with the platform-specific backend via `-DCLR_BUILD_HIP=ON` [.jenkins/Jenkinsfile:37-51]().

### Testing Strategy
Tests are categorized and executed via `ctest`. Certain flaky or resource-intensive tests are excluded from automated runs to maintain pipeline stability:
- **Excluded AMD Tests**: `hipMultiThreadDevice-pyramid`, `hipMemoryAllocateCoherentDriver` [Jenkinsfile:184]().
- **Excluded NVIDIA Tests**: `Unit_hipMemcpyHtoD_Positive_Synchronization_Behavior`, `Unit_hipMemcpy_Positive_Synchronization_Behavior`, `Unit_hipFreeNegativeHost` [.jenkins/Jenkinsfile:86]().

Sources: [Jenkinsfile:184](), [.jenkins/Jenkinsfile:84-87]()

## Docker Infrastructure

Docker is used to encapsulate the entire ROCm/HIP software stack for both building and deployment.

- **Build Image**: `dockerfile-build-ubuntu-16.04` creates a user `jenkins` with a specific `user_uid` and provides password-less sudo privileges to execute build stages [docker/dockerfile-build-ubuntu-16.04:11-18]().
- **Deployment Image**: `dockerfile-hip-ubuntu-16.04` installs the generated `.deb` packages, including `hip-devel`, `hip-runtime-amd`, `hip-doc`, and `hip-samples` into a clean base image [docker/dockerfile-hip-ubuntu-16.04:15-20]().

For details, see [CI/CD Pipelines](#7.2).

Sources: [docker/dockerfile-build-ubuntu-16.04](), [docker/dockerfile-hip-ubuntu-16.04]()

---

