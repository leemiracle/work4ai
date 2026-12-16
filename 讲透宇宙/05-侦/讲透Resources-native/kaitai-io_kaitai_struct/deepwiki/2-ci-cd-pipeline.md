<!-- source: DeepWiki mcp.deepwiki.com · repo kaitai-io/kaitai_struct · page 2 CI/CD Pipeline · fetched 2026-11-16 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/run-zizmor.yml](.github/workflows/run-zizmor.yml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for Kaitai Struct. It covers the automated processes that build, test, package, and distribute the Kaitai Struct compiler and related components.

## Pipeline Overview

The Kaitai Struct project uses GitHub Actions as its primary CI/CD platform, replacing the legacy Travis CI infrastructure. The pipeline automatically builds the compiler for multiple targets (JVM and JavaScript), packages it in various formats (Debian `.deb`, universal `.zip`, and npm), and publishes these packages to appropriate repositories.

```mermaid
graph TD
    subgraph "GitHub Actions (main.yml)"
        direction TB
        KSC_JOB["job: ksc"]
        BUILD_COMP["step: build-compiler"]
        PUBLISH_ARTIFACTS["step: publish ksc to artifacts"]
        PUBLISH_APT["step: publish deb to repo"]
        BUILD_FORMATS["step: build-formats"]
        PUBLISH_CI_TARGETS["step: publish formats to ci_targets"]

        KSC_JOB --> BUILD_COMP
        BUILD_COMP --> PUBLISH_ARTIFACTS
        BUILD_COMP --> PUBLISH_APT
        BUILD_COMP --> BUILD_FORMATS
        BUILD_FORMATS --> PUBLISH_CI_TARGETS
    end

    subgraph "Code Entities"
        SBT["sbt (compile, fastOptJS, etc.)"]
        APT_ACTION["kaitai-io/repo-apt-handle"]
        FORMAT_SCRIPT["tests/build-formats"]
        PUBLISH_SCRIPT["tests/push_artifacts/publish"]
    end

    BUILD_COMP -.-> SBT
    PUBLISH_APT -.-> APT_ACTION
    BUILD_FORMATS -.-> FORMAT_SCRIPT
    PUBLISH_CI_TARGETS -.-> PUBLISH_SCRIPT
```

Sources: [.github/workflows/main.yml:16-93]()

## Travis CI Configuration

While GitHub Actions is the current primary CI, the project maintains historical context and legacy configurations within Travis CI. This infrastructure was historically responsible for the initial automation of compiler builds and publication.

For details, see [Travis CI Configuration](#2.1).

## GitHub Actions Workflow

The modern CI/CD pipeline is defined in `.github/workflows/main.yml`. This workflow manages the end-to-end lifecycle of the compiler and format validation.

### Main Workflow (`main.yml`)
The main workflow runs on every push to `master` and on all pull requests [.github/workflows/main.yml:3-7](). It leverages `sbt` to build the compiler for the JVM and JS targets, including specialized tasks like `buildNpmJsFile` and `compilerJVM/debian:packageBin` [.github/workflows/main.yml:37-44]().

### Security and Maintenance
- **Zizmor**: The project uses `run-zizmor.yml` to perform security analysis on the GitHub Actions workflows themselves [.github/workflows/run-zizmor.yml:1-19]().
- **Dependabot**: Automated dependency management for GitHub Actions is configured to check for updates weekly [.github/dependabot.yml:1-10]().

For details, see [GitHub Actions Workflow](#2.2).

## Build and Distribution Flow

The pipeline orchestrates several distinct distribution channels to ensure Kaitai Struct is available across different ecosystems.

| Target | Mechanism | Code Reference |
| :--- | :--- | :--- |
| **JVM (Generic)** | Universal `.zip` artifact | `compilerJVM/universal:packageBin` [.github/workflows/main.yml:44-44]() |
| **Debian/Ubuntu** | `.deb` via Apt repository | `kaitai-io/repo-apt-handle` [.github/workflows/main.yml:61-68]() |
| **JavaScript/Web** | npm package & JS file | `fastOptJS`, `buildNpmPackage` [.github/workflows/main.yml:40-42]() |
| **Regenerated Code** | Git push to `ci_targets` | `tests/push_artifacts/publish` [.github/workflows/main.yml:83-91]() |

```mermaid
flowchart LR
    subgraph "Build System"
        SBT_RUN["sbt build"]
    end

    subgraph "Distribution Targets"
        GH_ARTIFACTS["GitHub Artifacts"]
        AZURE_APT["Azure Storage (Apt Repo)"]
        CI_TARGETS_REPO["kaitai-io/ci_targets"]
    end

    SBT_RUN -- "upload-artifact" --> GH_ARTIFACTS
    SBT_RUN -- "repo-apt-handle" --> AZURE_APT
    SBT_RUN -- "git push (kaitai-bot)" --> CI_TARGETS_REPO
```

Sources: [.github/workflows/main.yml:48-93]()

## Format Validation and `ci_targets`

A critical part of the CI pipeline is ensuring that changes to the compiler do not break the generation of existing formats. The `build-formats` step [.github/workflows/main.yml:72-75]() executes the `tests/build-formats` script, which compiles all `.ksy` files in the `formats` submodule. 

On successful builds of the `master` branch, the resulting source code for all target languages is pushed to the `ci_targets` repository [.github/workflows/main.yml:77-93](). This allows for tracking "diffs" in compiler output over time and provides a central location for language-specific CI suites to pull generated code for testing.

Sources: [.github/workflows/main.yml:72-93]()

---

