<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 7 Deployment, Build, and Release · fetched 2026-12-14 -->

# Deployment, Build, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [deploy/compose/compose.yaml](deploy/compose/compose.yaml)
- [deploy/compose/test_compose.py](deploy/compose/test_compose.py)
- [docs/getting-started/install-options.md](docs/getting-started/install-options.md)
- [docs/maintainers.md](docs/maintainers.md)
- [docs/zh/getting-started/install-options.md](docs/zh/getting-started/install-options.md)
- [docs/zh/maintainers.md](docs/zh/maintainers.md)
- [scripts/build-core-distribution.sh](scripts/build-core-distribution.sh)
- [scripts/ci_plan.py](scripts/ci_plan.py)
- [scripts/ci_plan_test.py](scripts/ci_plan_test.py)
- [scripts/compose-smoke.py](scripts/compose-smoke.py)
- [scripts/publish-core-release.py](scripts/publish-core-release.py)
- [scripts/publish-core-release.test.py](scripts/publish-core-release.test.py)
- [scripts/render-compose.py](scripts/render-compose.py)

</details>



This page provides a high-level overview of how OpenAgentCore (OAC) is packaged, installed, and released. It covers the various components involved in the build and release process, the installation methods, and the continuous integration (CI) workflows that ensure code quality and proper distribution. For detailed information on each topic, please refer to the linked child pages.

## Installation and Compose Topology

OAC offers several installation methods, primarily focusing on Docker Compose for self-hosting. The core installation process is managed by shell scripts (`install.sh` for Unix-like systems and `install.ps1` for Windows) which orchestrate the deployment of OAC's services. These scripts utilize a `compose.yaml` file [deploy/compose/compose.yaml:1-124]() to define the service topology, including an `init` service for one-time setup, a `database` service (PostgreSQL), the `core` service, and the `web` console.

The `compose.yaml` template [deploy/compose/compose.yaml:1-124]() pins specific image versions for `init`, `core`, and `web` to ensure consistent deployments. Secrets, such as the PostgreSQL password and Core key, are generated automatically during the initial setup and stored in Docker volumes [deploy/compose/compose.yaml:13-17,29-37,70-84,106-116](). The installer also handles ingress configuration and can be adapted for various hosting platforms like Dokploy and Coolify. Source installations are also supported for development purposes.

For details, see [Installation and Compose Topology](#7.1).

### OAC Docker Compose Service Topology

```mermaid
graph TD
    subgraph "Host Machine"
        A[install.sh / install.ps1] --> B(Docker Compose)
        B -- "Manages" --> C(Docker Volumes)
        B -- "Manages" --> D(Docker Network)
    end

    subgraph "Docker Compose Services"
        init_svc[init Service]
        db_svc[database Service (PostgreSQL)]
        core_svc[core Service]
        web_svc[web Service]
    end

    init_svc -- "Generates secrets, node installer metadata" --> C
    db_svc -- "Stores persistent data" --> C
    core_svc -- "Connects to" --> db_svc
    core_svc -- "Exposes API" --> web_svc
    web_svc -- "Serves UI, forwards API" --> core_svc
    web_svc -- "Published Port" --> A

    style init_svc fill:#f9f,stroke:#333,stroke-width:2px
    style db_svc fill:#bbf,stroke:#333,stroke-width:2px
    style core_svc fill:#bfb,stroke:#333,stroke-width:2px
    style web_svc fill:#ffb,stroke:#333,stroke-width:2px
    style A fill:#eee,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:2px
    style D fill:#eee,stroke:#333,stroke-width:2px
```
Sources: [docs/getting-started/install-options.md:7-17](), [deploy/compose/compose.yaml:1-124]()

## Configuration Reference and Operations

OAC's configuration is managed through a combination of process settings and runtime settings stored in the database. Process settings, such as `OAC_PUBLIC_URL`, `OAC_HOST`, and `OAC_WEB_PORT`, are typically defined in an `.env` file [docs/getting-started/install-options.md:50-56]() and can be modified after installation. The `oac apply` command is used to apply these changes.

The Core key is a critical security credential generated during installation and used for authentication. Operational tasks include backing up data volumes, upgrading OAC to newer versions (which often requires a fresh Compose project and data volume due to version policy [docs/getting-started/install-options.md:45-46]()), and managing the sandbox backend configuration.

For details, see [Configuration Reference and Operations](#7.2).

## Distribution Artifacts and Release Pipeline

The OAC release pipeline generates a comprehensive set of distribution artifacts from a single commit [docs/maintainers.md:9](). These artifacts include:

*   **Control Archive**: Contains the installer scripts (`install.sh`, `install.ps1`), the `oac` command-line tool, and Docker images for Core, Web, and ingress [docs/maintainers.md:9]().
*   **Offline Archive**: An optional, larger archive that includes the Runtime image and node artifacts in addition to the control archive contents [docs/maintainers.md:44]().
*   **Native Installers**: Platform-specific installers for `oac-daemon` on Linux amd64, macOS arm64, and Windows amd64 [docs/maintainers.md:49-51]().
*   **Harness Runtime Images**: Docker images for various harnesses like Codex, Claude SDK, and MiniMax Code [docs/maintainers.md:60-99]().

The `scripts/core-distribution-manifest.py` script plays a central role in recording the manifest of these artifacts, including commit hashes, image digests, and checksums [docs/maintainers.md:40](). The `publish-core-release.py` script handles the publication of these artifacts to GitHub Releases and GitHub Container Registry (GHCR) [scripts/publish-core-release.test.py:119]().

For details, see [Distribution Artifacts and Release Pipeline](#7.3).

### OAC Distribution Artifacts

```mermaid
graph TD
    subgraph "Source Code (Git Commit)"
        A[Repository Root]
    end

    subgraph "Build Process (make build-core-distribution)"
        A --> B(scripts/prepare-release-runtimes.sh)
        B --> C(scripts/build-core-distribution.sh)
        C -- "Generates" --> D(Control Archive)
        C -- "Generates" --> E(Offline Archive - Optional)
        C -- "Generates" --> F(Native Installers)
        C -- "Generates" --> G(Harness Runtime Images)
        C -- "Records metadata" --> H(core-distribution-manifest.py)
    end

    subgraph "Release Process (publish-core-release.py)"
        D --> I(GitHub Releases)
        E --> I
        F --> I
        G --> J(GHCR - GitHub Container Registry)
        I -- "Uploads" --> K(install.sh, install.ps1)
        I -- "Uploads" --> L(oac-native-installer-*.tar.gz)
        J -- "Publishes" --> M(oac-core, oac-web, oac-runtime, oac-ingress)
    end

    style A fill:#eee,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#eee,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#ffb,stroke:#333,stroke-width:2px
    style L fill:#ffb,stroke:#333,stroke-width:2px
    style M fill:#ffb,stroke:#333,stroke-width:2px
```
Sources: [docs/maintainers.md:9-12,40,44,49-51,60-99](), [scripts/build-core-distribution.sh:1-290](), [scripts/publish-core-release.test.py:119]()

## CI Workflows and Checks

OpenAgentCore employs a robust Continuous Integration (CI) system to ensure code quality and proper functioning across various components. The `Makefile` [Makefile:1-219]() defines numerous targets for building, testing, and checking different parts of the codebase.

The `scripts/ci_plan.py` script [scripts/ci_plan.py:1-240]() is crucial for optimizing CI workflows. It analyzes changed files in a pull request or commit and determines which specific jobs (`hygiene`, `distribution`, `backend`, `harness`, `web`, `api`, `native`, `lint`, etc.) need to be executed [scripts/ci_plan.py:10-11,55-89](). This intelligent job selection prevents unnecessary runs and speeds up the feedback loop.

GitHub Actions workflows, such as `check.yml` [.github/workflows/check.yml:1-378]() and `release.yml` [.github/workflows/release.yml:1-169](), orchestrate these checks. The `check.yml` workflow runs various tests, including backend tests (with sharding for integration tests [.github/workflows/check.yml:65-70]()), distribution checks, and web acceptance tests. The `release.yml` workflow is responsible for building and publishing release artifacts, including native installers and Docker images.

For details, see [CI Workflows and Checks](#7.4).

### CI Job Selection Workflow

```mermaid
graph TD
    A[Git Push / Pull Request] --> B(scripts/ci_plan.py)
    B -- "Analyzes changed files" --> C{Determine Affected Jobs}

    subgraph "CI Jobs"
        J1[hygiene]
        J2[distribution]
        J3[compose]
        J4[backend]
        J5[harness]
        J6[example]
        J7[web]
        J8[web-acceptance]
        J9[website]
        J10[api]
        J11[native]
        J12[lint]
    end

    C -- "Selects" --> J1
    C -- "Selects" --> J2
    C -- "Selects" --> J3
    C -- "Selects" --> J4
    C -- "Selects" --> J5
    C -- "Selects" --> J6
    C -- "Selects" --> J7
    C -- "Selects" --> J8
    C -- "Selects" --> J9
    C -- "Selects" --> J10
    C -- "Selects" --> J11
    C -- "Selects" --> J12

    J1 -- "make check-names" --> D(Code Quality)
    J2 -- "make build-core-distribution" --> E(Distribution Artifacts)
    J3 -- "scripts/compose-smoke.py" --> F(Compose Deployment)
    J4 -- "make check-core" --> G(Core Service Tests)
    J5 -- "make check-claude-sdk" --> H(Harness Tests)
    J7 -- "make check-web" --> I(Web Console Tests)
    J11 -- "scripts/build-native-installer.mjs" --> K(Native Installers)

    style A fill:#eee,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:2px
    style J1 fill:#f9f,stroke:#333,stroke-width:2px
    style J2 fill:#f9f,stroke:#333,stroke-width:2px
    style J3 fill:#f9f,stroke:#333,stroke-width:2px
    style J4 fill:#f9f,stroke:#333,stroke-width:2px
    style J5 fill:#f9f,stroke:#333,stroke-width:2px
    style J6 fill:#f9f,stroke:#333,stroke-width:2px
    style J7 fill:#f9f,stroke:#333,stroke-width:2px
    style J8 fill:#f9f,stroke:#333,stroke-width:2px
    style J9 fill:#f9f,stroke:#333,stroke-width:2px
    style J10 fill:#f9f,stroke:#333,stroke-width:2px
    style J11 fill:#f9f,stroke:#333,stroke-width:2px
    style J12 fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [scripts/ci_plan.py:10-11,55-89](), [Makefile:1-219](), [.github/workflows/check.yml:1-378]()

---

