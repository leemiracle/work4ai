<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 9 Infrastructure & DevOps · fetched 2026-11-19 -->

# Infrastructure & DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/e2e-release-gate-manifest.md](.github/ci/e2e-release-gate-manifest.md)
- [.github/ci/e2e-release-gate-tests.txt](.github/ci/e2e-release-gate-tests.txt)
- [.github/ci/e2e-release-watch-tests.txt](.github/ci/e2e-release-watch-tests.txt)
- [.github/workflows/_e2e-job.yml](.github/workflows/_e2e-job.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/fork-verify.yml](.github/workflows/fork-verify.yml)
- [.github/workflows/full-tests-nightly.yml](.github/workflows/full-tests-nightly.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/release-verify.yml](.github/workflows/release-verify.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [deploy/Dockerfile](deploy/Dockerfile)
- [deploy/entrypoint.sh](deploy/entrypoint.sh)
- [scripts/docker_build.sh](scripts/docker_build.sh)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/README_zh.md](tests/integration/README_zh.md)
- [tests/unit/agents/skill_system/test_hub_helpers.py](tests/unit/agents/skill_system/test_hub_helpers.py)
- [tests/unit/deploy/test_python_runtime.py](tests/unit/deploy/test_python_runtime.py)

</details>



The QwenPaw infrastructure provides portability and developer velocity, using robust installation scripts, multi-stage Docker builds, and automated CI/CD pipelines. The system supports diverse deployment targets including local environments (Linux/macOS/Windows), containerized clouds, and standalone desktop applications.

For deep technical details, see the child pages:
- [Docker Deployment](#9.1) — Multi-stage Dockerfile, supervisord config, volume layout, env vars, entrypoint script, dependency maintenance docs.
- [CI/CD & Testing](#9.2) — GitHub Actions workflows, packaging scripts, unit/contract/integration test structure, channel contract tests.
- [Backup & Restore](#9.3) — Snapshot lifecycle, backup zip contents, SQLite snapshots, safe-swap atomic restore, checkpoints, Backup settings UI.

### Deployment Overview
*   **Installation Scripts**: Automated `uv`-based installers and build wrappers for cross-platform local and container setup [scripts/docker_build.sh:1-40](), along with packaging scripts.
*   **Docker**: A production-ready container image defined in `deploy/Dockerfile` with pre-configured dependencies like Chromium and Xvfb for headless browser operations [deploy/Dockerfile:1-161]().
*   **CI/CD**: GitHub Actions workflows for automated testing, release orchestration (`.github/workflows/release.yml`), and multi-registry image publishing [.github/workflows/docker-release.yml:1-110](), [.github/workflows/publish-pypi.yml:1-117]().
*   **Backup & Restore**: A snapshot system for preserving workspaces, configurations, and encrypted secrets via atomic operations `[src/qwenpaw/backup/_ops/restore.py:60-68]()`.

### DevOps Entity Mapping
```mermaid
graph "DevOpsTopology" {
    subgraph "Build_and_Package"
        Dockerfile["deploy/Dockerfile"]
        docker_build["scripts/docker_build.sh"]
        release_verify[".github/workflows/release-verify.yml"]
        docker_release[".github/workflows/docker-release.yml"]
    end

    subgraph "Runtime_Control"
        entrypoint["deploy/entrypoint.sh"]
        supervisord_conf["deploy/config/supervisord.conf.template"]
        app_bootstrap["src/qwenpaw/app/_app.py"]
    end

    subgraph "Verification_Space"
        tests_yml[".github/workflows/tests.yml"]
        full_tests_nightly[".github/workflows/full-tests-nightly.yml"]
        restore_op["src/qwenpaw/backup/_ops/restore.py"]
    end

    Dockerfile --> supervisord_conf
    docker_build --> Dockerfile
    entrypoint --> supervisord_conf
    app_bootstrap --> restore_op
    tests_yml --> full_tests_nightly
}
```
Sources: [deploy/Dockerfile:1-161](), [scripts/docker_build.sh:1-40](), [src/qwenpaw/app/_app.py:1-92](), [src/qwenpaw/backup/_ops/restore.py:60-68](), [.github/workflows/tests.yml:1-174](), [.github/workflows/full-tests-nightly.yml:1-184]()

---

## Docker Deployment

The QwenPaw Docker environment is a multi-stage build that encapsulates both the React frontend and the FastAPI backend. It handles headless browser operations for web-based skills using Playwright and Chromium.

For details, see [Docker Deployment](#9.1).

### Key Components
*   **Multi-stage Build**: The first stage builds the console frontend using Node.js [deploy/Dockerfile:9-13](), while the second stage prepares a standalone Python runtime, system dependencies, and Chromium sandbox [deploy/Dockerfile:20-104]().
*   **Process Management**: Uses `supervisord` via templates configured in entrypoints to manage runtime services [deploy/config/supervisord.conf.template](), [deploy/entrypoint.sh:52-55]().
*   **Environment Configuration**: Supports filtering messaging channels via `QWENPAW_DISABLED_CHANNELS` and `QWENPAW_ENABLED_CHANNELS` [deploy/Dockerfile:46-49]().
*   **Auto-Initialization**: The `entrypoint.sh` script automatically checks for `config.json` and runs `qwenpaw init --defaults --accept-security` if missing [deploy/entrypoint.sh:41-48]().

Sources: [deploy/Dockerfile:1-161](), [deploy/entrypoint.sh:1-55](), [scripts/docker_build.sh:1-40](), [deploy/config/supervisord.conf.template:1-42]()

---

## CI/CD & Testing

QwenPaw employs a comprehensive GitHub Actions suite to ensure code quality, build verification, and reliable releases across platforms [.github/workflows/tests.yml:1-174](), [.github/workflows/full-tests-nightly.yml:1-184](), [.github/workflows/_e2e-job.yml:1-167](). Integration and contract tests run through structured priorities and automated fixtures [tests/integration/README.md:1-180]().

For details, see [CI/CD & Testing](#9.2).

### Workflow Architecture
*   **Testing Tiers**: `.github/workflows/tests.yml` executes unit tests and checks channel contracts for pull requests [.github/workflows/tests.yml:1-174](), while `.github/workflows/full-tests-nightly.yml` runs comprehensive nightly suites with coverage tracking [.github/workflows/full-tests-nightly.yml:1-184]().
*   **End-to-End Playwright Tests**: Runs browser-based validation via reusable jobs in `.github/workflows/_e2e-job.yml` against an isolated backend subprocess [._github/workflows/_e2e-job.yml:1-167]().
*   **Release Verification**: Ensures build output safety and server readiness across PyPI and Docker artifacts via `.github/workflows/release-verify.yml` [.github/workflows/release-verify.yml:1-198]().

Sources: [.github/workflows/tests.yml:1-174](), [.github/workflows/full-tests-nightly.yml:1-184](), [.github/workflows/_e2e-job.yml:1-167](), [.github/workflows/release-verify.yml:1-198](), [tests/integration/README.md:1-180]()

---

## Backup & Restore

QwenPaw implements robust state isolation and backup management to protect user data, agent workspaces, configurations, and encrypted secrets. SQLite databases are safely snapshotted using standalone worker isolation `[src/qwenpaw/backup/_ops/sqlite_snapshot.py:26-35]()`.

For details, see [Backup & Restore](#9.3).

### Backup & Restore Architecture
```mermaid
graph "BackupTopology" {
    subgraph "Backup_Pipeline"
        sqlite_snap["src/qwenpaw/backup/_ops/sqlite_snapshot.py"] --> zip_archive["Backup Archive ZIP"]
    end

    subgraph "Restore_Pipeline"
        zip_archive --> restore_mod["src/qwenpaw/backup/_ops/restore.py"]
        restore_mod --> preflight["preflight_restore()"]
        preflight --> safe_swap["safe_swap atomic restore"]
    end
}
```
Sources: [src/qwenpaw/backup/_ops/sqlite_snapshot.py:26-35](), [src/qwenpaw/backup/_ops/restore.py:60-92]()

### Backup Configuration
*   **Storage Path**: Backups reside in `QWENPAW_BACKUP_DIR`, defaulting to `/app/working.backups` in containerized setups [deploy/Dockerfile:42]().
*   **Working Directories**: Preserves state across `QWENPAW_WORKING_DIR` and `QWENPAW_SECRET_DIR` [deploy/Dockerfile:40-41]().

Sources: [deploy/Dockerfile:37-43](), [src/qwenpaw/backup/_ops/restore.py:60-92]()

---

## Installation Scripts & Environment Bootstrap

QwenPaw provides installation mechanisms via automated scripts and container entrypoints ensuring consistent environments across operating systems.

### Script Capabilities
| Component | Implementation | Key Features |
| :--- | :--- | :--- |
| **Docker Build Script** | `scripts/docker_build.sh` | Multi-stage image compilation with channel exclusions and tag management [scripts/docker_build.sh:1-40]() |
| **Python Runtime Stager** | `scripts/pack-tauri/stage_python_runtime.py` | Standalone CPython packaging and venv preparation tested via [tests/unit/deploy/test_python_runtime.py:1-69]() |
| **Container Entrypoint** | `deploy/entrypoint.sh` | Handles security warnings, config checks, and supervisord bootstrapping [deploy/entrypoint.sh:1-55]() |

Sources: [scripts/docker_build.sh:1-40](), [tests/unit/deploy/test_python_runtime.py:1-69](), [deploy/entrypoint.sh:1-55]()

---

## Startup & Profiling

Upon execution, the system initializes through application startup commands or container entrypoints managed by `supervisord` [deploy/config/supervisord.conf.template:1-42](). The FastAPI application bootstrap `[src/qwenpaw/app/_app.py:1-92]()` initializes background watchdogs such as `_browser_idle_watchdog` for browser resource management `[src/qwenpaw/app/_app.py:137-148]()`.

### Startup Configuration
*   **Port Mapping**: Defaults to `8088`, configurable via `QWENPAW_PORT` [deploy/Dockerfile:154]().
*   **Browser Sandbox**: Playwright uses system Chromium with `--no-sandbox` for container environments [deploy/Dockerfile:96]().
*   **Security Notice**: The entrypoint warns users if `QWENPAW_AUTH_ENABLED` is disabled in container binds [deploy/entrypoint.sh:20-38]().
*   **Initialization**: Automatic execution of `qwenpaw init` if `config.json` is absent [deploy/entrypoint.sh:41-48]().

Sources: [deploy/Dockerfile:96-161](), [deploy/entrypoint.sh:20-55](), [src/qwenpaw/app/_app.py:1-148](), [deploy/config/supervisord.conf.template:1-42]()

---

