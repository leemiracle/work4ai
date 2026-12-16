<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 2 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/changes-filter.yaml](.github/changes-filter.yaml)
- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/conventional-labels.yml](.github/workflows/conventional-labels.yml)
- [.github/workflows/cross-platform-test.md](.github/workflows/cross-platform-test.md)
- [.github/workflows/cross-platform-test.yml](.github/workflows/cross-platform-test.yml)
- [.github/workflows/db-migration-validation.yml](.github/workflows/db-migration-validation.yml)
- [.github/workflows/docker-build-v2.yml](.github/workflows/docker-build-v2.yml)
- [.github/workflows/docker-nightly-build.yml](.github/workflows/docker-nightly-build.yml)
- [.github/workflows/js_autofix.yml](.github/workflows/js_autofix.yml)
- [.github/workflows/lint-js.yml](.github/workflows/lint-js.yml)
- [.github/workflows/lint-py.yml](.github/workflows/lint-py.yml)
- [.github/workflows/nightly_build.yml](.github/workflows/nightly_build.yml)
- [.github/workflows/py_autofix.yml](.github/workflows/py_autofix.yml)
- [.github/workflows/python_test.yml](.github/workflows/python_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_nightly.yml](.github/workflows/release_nightly.yml)
- [.github/workflows/style-check-py.yml](.github/workflows/style-check-py.yml)
- [.github/workflows/typescript_test.yml](.github/workflows/typescript_test.yml)
- [Makefile](Makefile)
- [scripts/ci/check_core_dependency_pins.py](scripts/ci/check_core_dependency_pins.py)
- [scripts/ci/test_core_dependency_pins.py](scripts/ci/test_core_dependency_pins.py)
- [scripts/ci/test_release_workflow.py](scripts/ci/test_release_workflow.py)
- [scripts/ci/test_update_lfx_pre_release_dependency.py](scripts/ci/test_update_lfx_pre_release_dependency.py)
- [scripts/ci/test_update_pyproject_combined.py](scripts/ci/test_update_pyproject_combined.py)
- [scripts/ci/update_lfx_pre_release_dependency.py](scripts/ci/update_lfx_pre_release_dependency.py)
- [src/frontend/playwright.config.ts](src/frontend/playwright.config.ts)
- [src/lfx/tests/unit/test_patch_regexes.py](src/lfx/tests/unit/test_patch_regexes.py)

</details>



## Purpose and scope

This page gives contributors a high-level map of Langflow’s development tooling and build workflow. It connects local setup, frontend and Python package builds, Makefile commands, and automated checks; detailed instructions are covered by the child pages. The Makefile’s initialization path checks for `uv` and npm, installs backend and frontend dependencies, and installs pre-commit hooks. [Makefile:39-43]() [Makefile:85-89]()

Sources: [Makefile:39-43]() [Makefile:85-89]()

## Build system architecture

Development work spans Python and frontend tooling. The Makefile coordinates common tasks, while CI workflows run checks and builds in GitHub Actions. The frontend’s Playwright configuration also shows how local development can run the backend and frontend together, alongside a local OpenAI-compatible test server. [Makefile:45-67]() [src/frontend/playwright.config.ts:122-173]()

| Area | Role in the workflow |
|---|---|
| `uv` | Installs the Python project and is checked by the Makefile. [Makefile:39-43]() [Makefile:79-89]() |
| npm | Frontend tooling; the Makefile checks for npm and invokes frontend installation during initialization. [Makefile:39-43]() [Makefile:85-89]() |
| Makefile | Offers contributor-facing entry points for setup, tests, builds, formatting, and cleanup. [Makefile:45-67]() |
| GitHub Actions | Runs CI, frontend tests, release, and cross-platform installation workflows. [.github/workflows/ci.yml:1-35]() [.github/workflows/typescript_test.yml:1-18]() [.github/workflows/release.yml:1-18]() [.github/workflows/cross-platform-test.yml:1-18]() |

Sources: [Makefile:39-43]() [Makefile:45-67]() [Makefile:79-89]() [.github/workflows/ci.yml:1-35]() [.github/workflows/typescript_test.yml:1-18]() [.github/workflows/release.yml:1-18]() [.github/workflows/cross-platform-test.yml:1-18]()

### Build and development workflow

The diagram maps contributor-facing activities to the corresponding code entities. `make init` coordinates dependency setup; the cross-platform workflow explicitly builds the frontend and package artifacts, while the Playwright configuration starts local services for browser tests. [Makefile:85-89]() [.github/workflows/cross-platform-test.yml:51-84]() [src/frontend/playwright.config.ts:122-173]()

**Contributor workflow mapped to code entities**

```mermaid
flowchart LR
    Developer["Contributor"] --> Makefile["Makefile"]
    Makefile --> Init["make init"]
    Init --> UV["uv sync"]
    Init --> FrontendInstall["make install_frontend"]
    Init --> Hooks["pre-commit install"]
    BuildWorkflow["cross-platform-test.yml"] --> FrontendBuild["make build_frontend"]
    BuildWorkflow --> PackageBuild["make build_langflow_base and make build_langflow"]
    Playwright["playwright.config.ts"] --> Backend["uvicorn langflow.main:create_app"]
    Playwright --> Frontend["npm start"]
    Playwright --> Stub["openai-compatible-server.mjs"]
```

Sources: [Makefile:79-89]() [.github/workflows/cross-platform-test.yml:51-84]() [src/frontend/playwright.config.ts:122-173]()

### CI checks and release flow

CI uses path filters and workflow inputs to decide which test suites to run. Separate workflows handle Python tests, TypeScript/Playwright tests, cross-platform installation checks, nightly builds, and manually triggered releases. The release workflow accepts package and Docker build options and validates its source before proceeding. [.github/workflows/ci.yml:1-35]() [.github/workflows/typescript_test.yml:17-50]() [.github/workflows/python_test.yml:1-17]() [.github/workflows/cross-platform-test.yml:1-18]() [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/release.yml:4-69]()

**Automation concepts mapped to workflow files**

```mermaid
flowchart LR
    Changes["Changed paths"] --> Filter["changes-filter.yaml"]
    Filter --> CI["ci.yml"]
    CI --> PythonTests["python_test.yml"]
    CI --> FrontendTests["typescript_test.yml"]
    CrossPlatform["cross-platform-test.yml"] --> InstallMatrix["OS architecture and Python matrix"]
    Nightly["nightly_build.yml"] --> NightlyRelease["release_nightly.yml"]
    ManualRelease["release.yml"] --> SourceValidation["validate-tag"]
```

Sources: [.github/changes-filter.yaml:1-44]() [.github/workflows/ci.yml:1-35]() [.github/workflows/python_test.yml:1-17]() [.github/workflows/typescript_test.yml:1-50]() [.github/workflows/cross-platform-test.yml:1-18]() [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/release.yml:4-18]()

## Build tools and configuration

The Makefile exposes common workflows without requiring contributors to invoke each underlying tool directly. Its `init` target checks for `uv` and npm, installs backend and frontend dependencies, and installs pre-commit hooks. For workspace membership, dependency resolution, and project manifests, see [Workspace Configuration](#2.1). [Makefile:39-43]() [Makefile:79-89]()

Sources: [Makefile:39-43]() [Makefile:79-89]()

### Frontend build pipeline

The frontend pipeline connects npm-based development to backend packaging. The cross-platform workflow installs frontend dependencies and runs `make build_frontend` before building Python packages. For Vite configuration, frontend dependencies, and how assets are packaged, see [Frontend Build Pipeline](#2.2). [.github/workflows/cross-platform-test.yml:60-84]()

Sources: [.github/workflows/cross-platform-test.yml:60-84]()

### Makefile orchestration

The Makefile’s help output groups common contributor activities: initialization, running the CLI, formatting, testing, building, documentation, and cleanup. Its targets also include backend installation, unit tests, and cache cleanup. For target-by-target usage, see [Makefile Commands](#2.3). [Makefile:45-67]() [Makefile:79-89]() [Makefile:95-121]() [Makefile:145-177]()

Sources: [Makefile:45-67]() [Makefile:79-89]() [Makefile:95-121]() [Makefile:145-177]()

### Local development workflow

Local setup is complemented by a Playwright harness that starts a local backend and frontend, configures a local database, and launches an OpenAI-compatible test server. The Makefile’s cleanup targets account for directories that may be mount points in a devcontainer. For environment setup, editor configuration, and agent guidance, see [Local Development Workflow](#2.4). [src/frontend/playwright.config.ts:122-173]() [Makefile:33-37]() [Makefile:111-120]()

Sources: [src/frontend/playwright.config.ts:122-173]() [Makefile:33-37]() [Makefile:111-120]()

## Summary

The contributor workflow is organized around Makefile entry points, separate Python and frontend tooling, and GitHub Actions automation. Local setup and build details are delegated to the child pages; CI and release workflows provide the automated checks and artifact paths that complement local development. [Makefile:45-67]() [.github/workflows/ci.yml:1-35]() [.github/workflows/release.yml:4-69]()

Sources: [Makefile:45-67]() [.github/workflows/ci.yml:1-35]() [.github/workflows/release.yml:4-69]()

For details, see:

- [Workspace Configuration](#2.1)
- [Frontend Build Pipeline](#2.2)
- [Makefile Commands](#2.3)
- [Local Development Workflow](#2.4)

---

