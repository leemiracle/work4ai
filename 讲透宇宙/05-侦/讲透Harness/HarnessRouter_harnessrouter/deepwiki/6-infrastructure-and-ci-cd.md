<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 6 Infrastructure and CI/CD · fetched 2026-11-13 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/images/02-first-screen-v2.png](docs/images/02-first-screen-v2.png)
- [docs/images/task-run.png](docs/images/task-run.png)
- [ui/public/logos/deepseek.png](ui/public/logos/deepseek.png)

</details>



This page provides a high-level overview of the build, packaging, and release infrastructure for HarnessRouter. The design centers on delivering a self-contained, all-in-one Docker image that simplifies deployment and release automation in a reproducible and license-compliant manner.

## Container Architecture

HarnessRouter adopts a "three processes in one container" architecture, bundling the UI, Gateway, and Runner within a single Docker image. This approach avoids multi-container orchestration complexity, instead relying on a supervised environment inside the container.

### Process Composition and Supervision

- The container runs three main services:
  - **UI:** The Next.js console frontend (`npm run build` produces static assets).
  - **Gateway:** The Python service implementing the Unified Harness Protocol (UHP).
  - **Runner:** The Python agent runner that spawns and orchestrates backend harnesses.

- These processes are launched under supervision by [tini](https://github.com/krallin/tini) to reap zombies and enable proper signal forwarding.

- The container's entrypoint script `docker/entrypoint.sh` manages:
  - Privilege separation between `root`, an unprivileged `agent` user, and session-level users with UIDs starting at 20000, ensuring filesystem security boundaries.
  - Initialization of persistent volume directories: `/data` for database, files, and installed harness CLIs, and `/data/workspaces` for session workspaces.
  - Write-wall permissions on the mounted volume, preventing unauthorized access between sessions.
  - Environment variable defaults for storage backend, runner identity, API keys, and authentication credentials.
  - Generation of an internal service key if not supplied, enabling signed internal communication between components.
  - Setting default console login credentials (`HR_AUTH_USER` / `HR_AUTH_PASSWORD`) if absent for initial access.

- Agent CLI harness binaries are **not** baked into the image due to licensing restrictions (e.g., Anthropic's Claude Code). Instead, they are installed lazily on first container startup into the `/data` volume, paying the installation cost once per volume lifetime rather than per container start. This key design maintains redistributability of the public image while satisfying license compliance.

| Responsibility                     | Location            | Responsibilities and Notes                                        |
|----------------------------------|---------------------|------------------------------------------------------------------|
| Container entrypoint lifecycle   | `docker/entrypoint.sh` (lines 1-115) | Privilege layout, volume setup, permissions, key generation, defaults |
| Process supervision with tini    | `Dockerfile` (lines 59-60)  | Installs and uses tini as the container init                     |
| Multi-process run command         | `docker/entrypoint.sh` (line ~110) | Starts `gateway`, `runner`, and `ui` processes with appropriate user mappings |

For an in-depth walkthrough of the multi-stage build, image layers, entrypoint script, and the privilege model, see [Docker Image and Container Composition](#6.1).

**Sources:**
- [docker/entrypoint.sh:1-115]()
- [Dockerfile:1-126]()

---

## CI/CD and Release Pipeline

HarnessRouter's continuous integration and release automation are implemented with GitHub Actions, focusing on correctness, reproducibility, license compliance, and multi-architecture support.

### Release Workflow Overview

- The release process is triggered on annotated version tags (e.g., `v0.4.3`), or manually via workflow dispatch inputs.

- A crucial design goal is **native multi-architecture builds**:
  - Separate runners build for `linux/amd64` and `linux/arm64`.
  - No emulated QEMU builds — this improves build time drastically and guarantees native binaries.

- Each architecture build independently:
  - Resolves the exact SHAs of the **skills** and **starter kits** repositories to pin build inputs consistently.
  - Builds the Docker image by passing `HR_SKILLS_REF` and `HR_KITS_REF` build arguments to ensure identical codebases embedded.
  - Pushes the built image **by digest**, never tagging immediately to avoid partial or inconsistent tags.
  - Runs a **smoke test** that performs a clean container start with a fresh volume to verify that the agent CLI installation succeeds on that architecture. Failures at this stage block the release.

- After both architectures build and smoke test successfully, a manifest list is created and tagged with the version, atomically associating both platform images under the same tag. This eliminates the risk of clients pulling incomplete or emulated images during rollout delays.

- The release publishing credentials (`DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`) are stored as GitHub repository secrets, reducing human error and credential leakage risk.

- The workflow also creates a GitHub Release object matching the Docker tag for integration with GitHub UI and external tooling.

- By designing the release to only publish after all gates pass and manifest merging is complete, HarnessRouter enforces a high bar of stability and correctness per release.

For implementation details, steps, and reasoning, see [Release Pipeline and Smoke Testing](#6.2).

---

### Supporting Automation and Workflows

Beyond the release workflow, several additional GitHub Actions workflows and automation scripts maintain code quality and repository governance:

- **`tests.yml`**: Runs continuous integration tests covering gateway, runner, UI, and protocol conformance.

- **`conformance-measure/remeasure`**: Automation related to the UHP conformance checks and measuring compliance scores.

- **`open-pr.yml`**: Automation that handles PR lifecycle tasks.

- **`readme-stars.yml` and star-badge scripts**: Periodically update star count badges in the README to reflect accurate GitHub metrics, seen prominently in the UI.

- Asset management workflows for branding and images ensure the UI stays consistent with repo branding standards.

These pipelines complement the release process by continuously validating code correctness and repository health.

See [Other Workflows and Repo Automation](#6.3) for deeper coverage.

**Sources:**
- [.github/workflows/release.yml:1-155]()
- [README.md:13]()

---

## Infrastructure to Code Mapping

To connect natural language concepts of infrastructure with concrete code artifacts, the following diagrams illustrate how major infrastructure and CI/CD responsibilities map into code components and workflows.

### Container Boot Sequence Mapping

This diagram tracks the container boot lifecycle as managed by `docker/entrypoint.sh`, showing the sequence from container start to process supervision, with each step associated with code locations.

```mermaid
graph TD
    subgraph Entrypoint["Entrypoint Lifecycle (docker/entrypoint.sh)"]
        Start["Container Start"] --> Privilege["Privilege Layout (root, agent, session UIDs)"]
        Privilege --> CreateDataDir["Create $HR_DATA_DIR (/data)"]
        CreateDataDir --> CreateWorkspaceDir["Create $HARNESS_WORKSPACE (/data/workspaces)"]
        CreateWorkspaceDir --> WriteWall["Set write-wall permissions for directories"]
        WriteWall --> SetEnvDefaults["Set env vars: HR_BACKING, HR_IDENTITY_MODE, etc."]
        SetEnvDefaults --> GenerateKey["Generate HARNESS_INTERNAL_KEY if unset"]
        GenerateKey --> SetupAuth["Set default console auth (HR_AUTH_USER, HR_AUTH_PASSWORD)"]
        SetupAuth --> StartProcesses["Start tini and supervised processes"]
    end

    Privilege --- [docker/entrypoint.sh:9-21]
    CreateDataDir --- [docker/entrypoint.sh:29-30]
    CreateWorkspaceDir --- [docker/entrypoint.sh:35-36]
    WriteWall --- [docker/entrypoint.sh:38-64]
    SetEnvDefaults --- [docker/entrypoint.sh:73-90]
    GenerateKey --- [docker/entrypoint.sh:103-105]
    SetupAuth --- [docker/entrypoint.sh:112-115]
```
**Sources:**
- [docker/entrypoint.sh:9-115]()

---

### Release Pipeline Workflow Mapping

This diagram connects the conceptual flow of the multi-architecture release pipeline to specific GitHub Actions jobs and critical code or configuration references.

```mermaid
graph LR
    subgraph CIWorkflow["GitHub Actions Release Workflow (.github/workflows/release.yml)"]
        PlanJob["Job: plan (Resolve version, skills, kits)"] --> ResolveSkills["Resolve HR_SKILLS_REF"]
        PlanJob --> ResolveKits["Resolve HR_KITS_REF"]
        ResolveSkills --> BuildJob["Job: build (Build & push per arch)"]
        ResolveKits --> BuildJob
        BuildJob --> DiskCleanup["Disk reclaim on runner"]
        DiskCleanup --> PushImage["Build and push image by digest"]
        PushImage --> SmokeTest["Smoke Test container startup (clean volume)"]
        SmokeTest --> ManifestMerge["Job: merge manifest & tag release"]
    end

    subgraph CodeMentions["Code & Config References"]
        ResolveSkills --- [.github/workflows/release.yml:95-100]()
        ResolveKits --- [.github/workflows/release.yml:103-104]()
        DiskCleanup --- [.github/workflows/release.yml:126-130]()
        PushImage --- [.github/workflows/release.yml:145-151]()
        SmokeTest --- [.github/workflows/release.yml:152-155]()
    end
```
**Sources:**
- [.github/workflows/release.yml:1-155]()

---

HarnessRouter’s infrastructure and CI/CD approach emphasizes simplicity in deployment via a unified container, rigorous multi-arch validation, and automation that guarantees licensed, stable artifact releases. This layer abstracts away complex harness engineering tasks while providing robust automated delivery pipelines.

For full technical details with implementation specifics and scripts, refer to the linked child pages:

- [Docker Image and Container Composition](#6.1)  
- [Release Pipeline and Smoke Testing](#6.2)  
- [Other Workflows and Repo Automation](#6.3)

---

