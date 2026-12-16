<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 8 Build System & CI/CD · fetched 2026-11-16 -->

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-rc.yml](.github/workflows/build-rc.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [copaw/AGENTS.md](copaw/AGENTS.md)
- [install/agentteams-dashboard-tests.sh](install/agentteams-dashboard-tests.sh)
- [install/agentteams-install.ps1](install/agentteams-install.ps1)
- [install/agentteams-install.sh](install/agentteams-install.sh)
- [install/agentteams-verify.sh](install/agentteams-verify.sh)
- [manager/docker-legacy/Dockerfile.copaw-all-in-one](manager/docker-legacy/Dockerfile.copaw-all-in-one)
- [openclaw-base/Dockerfile](openclaw-base/Dockerfile)
- [tests/check-windows-appservice-normalization.ps1](tests/check-windows-appservice-normalization.ps1)

</details>



The AgentTeams build system is designed to produce multi-architecture container images (`linux/amd64` and `linux/arm64`) and ensure system stability through automated integration testing [Makefile:14](). It centers around a unified `Makefile` interface for local development, automated GitHub Actions workflows, and a robust verification pipeline [Makefile:1-19](), [.github/workflows/build.yml:1-25]().

Sources: [Makefile:1-19](), [.github/workflows/build.yml:1-25](), [install/agentteams-verify.sh:1-8]()

## Build System Architecture

The build system follows a layered approach where agent runtime images are built upon a common foundation (`openclaw-base`) to optimize layer caching and ensure consistency across runtimes [openclaw-base/Dockerfile:1-22]().

### Dependency Graph & Build Flow

The build process is hierarchical and reflected in the CI prepare job and `Makefile` targets. The `openclaw-base` image serves as the root, containing shared system dependencies [openclaw-base/Dockerfile:10-123](). The `agentteams-controller` provides the operational control plane logic [Makefile:37](), while specialized build contexts like `SHARED_LIB_CTX` inject common shell utilities into agent images [Makefile:87-89]().

Title: Build Dependency Flow
```mermaid
graph TD
    subgraph "BaseLayer"
        openclaw_base["openclaw-base"]
    end

    subgraph "ControlPlane"
        agentteams_controller["agentteams-controller"]
        agentteams_embedded["agentteams-embedded"]
    end

    subgraph "AgentRuntimes"
        agentteams_manager["agentteams-manager"]
        agentteams_manager_qwenpaw["agentteams-manager-qwenpaw"]
        agentteams_worker["agentteams-worker"]
        agentteams_copaw_worker["agentteams-copaw-worker"]
        agentteams_hermes_worker["agentteams-hermes-worker"]
        agentteams_qwenpaw_worker["agentteams-qwenpaw-worker"]
        agentteams_openhuman_worker["agentteams-openhuman-worker"]
    end

    openclaw_base --> agentteams_controller
    agentteams_controller --> agentteams_manager
    agentteams_controller --> agentteams_embedded
    openclaw_base --> agentteams_worker
    openclaw_base --> agentteams_copaw_worker
    openclaw_base --> agentteams_hermes_worker
    openclaw_base --> agentteams_qwenpaw_worker
    openclaw_base --> agentteams_openhuman_worker
    agentteams_controller --> agentteams_manager_qwenpaw
```
Sources: [.github/workflows/build.yml:41-51](), [Makefile:27-38](), [Makefile:135-152]()

### Makefile Interface

The `Makefile` is the primary entry point for all build and test operations. It handles registry configuration, platform flags, and versioning logic, including `IS_PRERELEASE` detection to prevent overwriting stable `latest` tags with release candidate versions [Makefile:99-105]().

| Command | Description | Code Pointer |
|:---|:---|:---|
| `make build` | Builds all container images for the native architecture locally | [Makefile:135]() |
| `make push` | Builds and pushes multi-arch images (`linux/amd64`, `linux/arm64`) using `docker buildx` | [Makefile:14]() |
| `make test` | Orchestrates the full integration test suite | [Makefile:11]() |
| `make clean` | Prunes local images and cleans up test containers | [Makefile:16]() |
| `make status` | Shows status of Manager and all Worker containers | [Makefile:17]() |

Sources: [Makefile:7-19](), [Makefile:113-127](), [Makefile:99-105]()

For details on image dependency graphs, multi-arch builds, shared build contexts, and promotion workflows, see **[Docker Image Build Pipeline](#8.1)**.

## CI/CD Workflows & Release Process

AgentTeams utilizes GitHub Actions to automate the lifecycle from code push to production release. The release automation workflow (`release.yml`) handles validation of multi-architecture image manifests, tag creation, auto-generation of release notes from merged PRs, and distribution summaries [.github/workflows/release.yml:1-110]().

The project maintains distinct build workflows to balance speed and stability:
*   **Regular Image Build (`build.yml`)**: Triggered by version tags or manual `workflow_dispatch`, supporting target selection such as `qwenpaw-worker` or `hermes-worker` [.github/workflows/build.yml:4-14]().
*   **Release Candidate Build (`build-rc.yml`)**: Implements an RC promotion strategy by computing a `base_stable_tag` for the base image to ensure that downstream images built during the RC phase use a fixed foundation [.github/workflows/build-rc.yml:48-53]().

Sources: [.github/workflows/build.yml:1-156](), [.github/workflows/build-rc.yml:1-125](), [.github/workflows/release.yml:1-110]()

For details on the multi-arch strategy, RC promotion, and build pipeline definitions, see **[Docker Image Build Pipeline](#8.1)**.

## Testing Framework & Shared Shell Libraries

The system employs a rigorous integration testing framework to validate the interaction between the Controller, Manager, and various Worker runtimes, backed by shared shell libraries.

### Integration & Verification Tests

Tests are orchestrated by `make test` and verified by specialized validation scripts:
*   **Post-Install Verification**: `agentteams-verify.sh` runs read-only reachability checks (MinIO, Matrix, Gateway, Console, Agent Health) to ensure successful deployment [install/agentteams-verify.sh:7-8]().
*   **Dashboard Regression**: `agentteams-dashboard-tests.sh` verifies the installer's Dashboard integration logic, ensuring `AGENTTEAMS_DASHBOARD_VERSION` remains independent of core system versions [install/agentteams-dashboard-tests.sh:2-6]().

Sources: [install/agentteams-verify.sh:7-8](), [install/agentteams-dashboard-tests.sh:2-6]()

For details on the integration test suite, sharding, and debugging logs, see **[Integration Testing Framework](#8.2)**. For details on shared shell utilities under `shared/` (`oss-credentials.sh`, `merge-openclaw-config.sh`, etc.), see **[Shared Shell Libraries & Their Tests](#8.3)**.

## Build System Entities

This diagram maps high-level build configuration variables and targets to their code representations in the `Makefile` and CI workflows, bridging natural language build concepts directly to code symbols [Makefile:23-89]().

Title: Build System Code Entities
```mermaid
graph LR
    subgraph "MakefileVariablesAndContexts"
        VAR_VER["VERSION"]
        VAR_REG["REGISTRY"]
        VAR_PLAT["MULTIARCH_PLATFORMS"]
        CTX_SHARED["SHARED_LIB_CTX"]
    end

    subgraph "MakefileTargets"
        T_BUILD["build-agentteams-controller"]
        T_PUSH["push-qwenpaw-worker"]
        T_MGR_QWEN["push-manager-qwenpaw"]
        T_EMB["build-embedded"]
    end

    subgraph "DockerImageArtifacts"
        IMG_MGR["agentteams-manager-qwenpaw:tag"]
        IMG_WKR["agentteams-qwenpaw-worker:tag"]
        IMG_EMB["agentteams-embedded:tag"]
    end

    VAR_VER --> T_BUILD
    VAR_REG --> T_PUSH
    VAR_PLAT --> T_PUSH
    CTX_SHARED --> T_BUILD
    
    T_BUILD --> IMG_MGR
    T_PUSH --> IMG_WKR
    T_MGR_QWEN --> IMG_MGR
    T_EMB --> IMG_EMB
```
Sources: [Makefile:23-47](), [Makefile:87-89](), [Makefile:135-152](), [Makefile:95-97]()

## Child Pages

*   **[Docker Image Build Pipeline](#8.1)** — Detailed look at `docker buildx` multi-arch compilation, shared build contexts (`--build-context shared=./shared/lib`), RC promotion flows, and build workflows (`build.yml`, `build-rc.yml`, `release.yml`).
*   **[Integration Testing Framework](#8.2)** — Deep dive into the `tests/` orchestration (`run-all-tests.sh`), test sharding, Matrix/MinIO client helpers, token tracking via `agent-metrics.sh`, and debugging utilities.
*   **[Shared Shell Libraries & Their Tests](#8.3)** — Overview of the `shared/` utility scripts (`oss-credentials.sh`, `merge-openclaw-config.sh`, etc.), their test suites, and container injection mechanisms.

---

