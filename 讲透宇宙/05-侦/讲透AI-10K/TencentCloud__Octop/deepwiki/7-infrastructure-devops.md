<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 7 Infrastructure & DevOps · fetched 2026-11-19 -->

# Infrastructure & DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/skills/publish/SKILL.md](.cursor/skills/publish/SKILL.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sync-main-to-develop.yml](.github/workflows/sync-main-to-develop.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [scripts/release_download_links.py](scripts/release_download_links.py)
- [tests/unit/test_release_download_links.py](tests/unit/test_release_download_links.py)

</details>



This section provides a high-level overview of the build systems, packaging targets, deployment topologies, storage backends, and CI/CD pipelines that support Octop. The project utilizes a modern Python 3.12+ stack combined with a React/Vite frontend, coordinated through multi-stage Docker builds, cross-platform desktop packaging, and automated GitHub Actions workflows.

For detailed technical references, refer to the child pages listed below:
- **[Docker Deployment](#7.1)** — Multi-stage `Dockerfile`, compose files, and entrypoints.
- **[Storage Backends & Workspace](#7.2)** — `BackendWorkspace` abstraction, resolvers, and path guards.
- **[Backup & Restore](#7.3)** — System archives, workspace bundling, and recovery flows.
- **[CI/CD & Testing](#7.4)** — GitHub Actions workflows, `Makefile` targets, `pre-commit` hooks, and test suites.
- **[Desktop App (Wails/Go)](#7.5)** — Go and Wails desktop packaging for Windows, macOS, and Linux.
- **[fnOS Packaging (.fpk)](#7.6)** — fnOS docker and native package layouts and scripts.

Sources: [CONTRIBUTING.md:3-76](), [AGENTS.md:41-54]()

## Build & Package Management

Octop uses `hatchling` as its build backend [pyproject.toml:1-3]() and `uv` for high-performance dependency management [Makefile:26-30](). The project is structured as a standard Python package with frontend assets pre-compiled and embedded into the source tree during the build process [Makefile:95-101]().

| Tool | Role |
| :--- | :--- |
| **hatchling** | Python build backend and wheel generation [pyproject.toml:1-3](). |
| **uv** | Dependency resolution, locking (`uv.lock`), and environment syncing [Makefile:26-30](). |
| **Vite** | Frontend build tool utilizing Vite/esbuild for minification and chunking [Makefile:99-100](). |
| **Makefile** | Centralized task runner for `install`, `lint`, `typecheck`, and `test` [Makefile:34-87](). |

Sources: [pyproject.toml:1-3](), [Makefile:26-30](), [Makefile:34-87](), [Makefile:95-100]()

## Deployment & Workspaces

Octop is deployed across multiple environments, ranging from containerized servers and cloud storage backends to native desktop apps and NAS packages.

### Docker Deployment
The deployment utilizes a multi-stage `Dockerfile` to separate the Node.js build environment from the lean Python runtime [docker/Dockerfile:36-61](). 
* For detailed build arguments, mirrors, and compose templates, see **[Docker Deployment](#7.1)**.

### Storage & Workspace Abstraction
Octop abstracts the filesystem via the `BackendWorkspace` architecture to allow agents to operate within isolated directories while supporting different storage adapters (Local FS, S3, Tencent Cloud COS, and Docker sandboxes) [AGENTS.md:111]().
* For details on path guards and storage resolvers, see **[Storage Backends & Workspace](#7.2)**.

### Backup & Restore
A built-in backup engine supports full-state exports, capturing SQLite databases and agent workspaces into compressed manifests for snapshotting and auto-backup [CHANGELOG.md:12-13]().
* For details on rehydration logic and CLI tools, see **[Backup & Restore](#7.3)**.

Sources: [docker/Dockerfile:36-61](), [AGENTS.md:111](), [CHANGELOG.md:12-13]()

## CI/CD Pipeline & Release Automation

The project uses GitHub Actions for continuous integration, quality gates, and automated releases [.github/workflows/release.yml:1-170](). 

### Quality Gates & Testing
The `ci.yml` workflow runs on pull requests, executing a matrix of tests across operating systems [.github/workflows/ci.yml:4-62](). The local development workflow relies on `Makefile` targets like `make all` and `make precommit`, which invoke `pytest` and frontend tests via `vitest` [Makefile:61-80](). The `pre-commit` hook uses a change-aware gate to run scoped tests [.githooks/pre-commit:1-64]().
* For details on test layout and hooks, see **[CI/CD & Testing](#7.4)**.

### Release & Synchronization
Releases are coordinated via GitHub Actions workflows and the `/publish` skill, updating `pyproject.toml`, `src/octop/__init__.py`, and `CHANGELOG.md` [.cursor/skills/publish/SKILL.md:4-7](). Tagging a release triggers `.github/workflows/release.yml` to build wheels, publish to PyPI, and create GitHub Releases [.github/workflows/release.yml:65-135](). Post-release synchronization is handled automatically by `.github/workflows/sync-main-to-develop.yml` [.github/workflows/sync-main-to-develop.yml:1-127]().
* For desktop packaging details, see **[Desktop App (Wails/Go)](#7.5)**.
* For fnOS store packaging, see **[fnOS Packaging (.fpk)](#7.6)**.

Sources: [.github/workflows/release.yml:1-170](), [.github/workflows/sync-main-to-develop.yml:1-127](), [Makefile:61-80](), [.githooks/pre-commit:1-64](), [.cursor/skills/publish/SKILL.md:4-7]()

## Infrastructure Maps

### Build to Runtime Mapping
This diagram maps source code entities and build commands to runtime artifacts.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["pyproject.toml"] -- "defines" --> B["[project.dependencies]"]
        C["dashboard/"] -- "compiled by" --> D["Makefile:build-frontend"]
        E["src/octop/"] -- "packaged into" --> F["Makefile:build-wheel"]
    end

    subgraph "Infrastructure Space"
        G["frontend-builder (Node)"] --> H["src/octop/dashboard/"]
        I["runtime (Python)"] --> J["uv sync"]
        K["Docker Image"] --> L["docker-entrypoint.sh"]
    end

    D -- "outputs to" --> H
    B -- "resolved by" --> J
    F -- "contains" --> K
    H -- "COPY --from" --> K
    J -- "installs to" --> K
```
Sources: [pyproject.toml:1-3](), [Makefile:92-124](), [docker/Dockerfile:36-61]()

### CI/CD Workflow Pipeline
This diagram bridges natural language release steps to GitHub Action workflows and repository scripts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Step1["Code Quality"]
        Step2["Version Bump"]
        Step3["Artifact Publish"]
        Step4["Sync Develop"]
    end

    subgraph "Code Entity Space"
        direction TB
        J1["ci.yml:build"] -- "calls" --> M1["Makefile:lint/test"]
        J2["publish skill"] -- "updates" --> V1["pyproject.toml:version"]
        J3["release.yml:github-release"] -- "runs" --> D1["softprops/action-gh-release"]
        J4["release.yml:publish"] -- "runs" --> W1["Makefile:publish"]
        J5["release.yml:sync-develop"] -- "dispatches" --> S1["sync-main-to-develop.yml"]
        J6["sync-main-to-develop.yml"] -- "merges" --> T1["main -> develop"]
    end

    Step1 --> J1
    Step2 --> J2
    Step3 --> J4
    Step3 --> J3
    J3 --> J5
    J5 --> J6
```
Sources: [.github/workflows/release.yml:27-155](), [.github/workflows/sync-main-to-develop.yml:1-127](), [.cursor/skills/publish/SKILL.md:4-7](), [Makefile:129-150]()

---

