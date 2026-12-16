<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 14 Infrastructure and CI/CD · fetched 2026-11-19 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/detect-changes/action.yml](.github/actions/detect-changes/action.yml)
- [.github/actions/get-app-token/action.yml](.github/actions/get-app-token/action.yml)
- [.github/actions/nix-setup/action.yml](.github/actions/nix-setup/action.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/deploy-site.yml](.github/workflows/deploy-site.yml)
- [.github/workflows/docs-site-checks.yml](.github/workflows/docs-site-checks.yml)
- [.github/workflows/js-autofix.yml](.github/workflows/js-autofix.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/live-providers.yml](.github/workflows/live-providers.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/remote-backends.yml](.github/workflows/remote-backends.yml)
- [.github/workflows/skills-index-freshness.yml](.github/workflows/skills-index-freshness.yml)
- [.github/workflows/skills-index.yml](.github/workflows/skills-index.yml)
- [.github/workflows/tests-os.yml](.github/workflows/tests-os.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [hermes_cli/archive_safe.py](hermes_cli/archive_safe.py)
- [hermes_cli/bang_shell.py](hermes_cli/bang_shell.py)
- [scripts/ci/check_catalog_cors.py](scripts/ci/check_catalog_cors.py)
- [scripts/ci/check_public_surface.py](scripts/ci/check_public_surface.py)
- [scripts/ci/classify_changes.py](scripts/ci/classify_changes.py)
- [scripts/ci/prompt_surface.py](scripts/ci/prompt_surface.py)
- [scripts/ci/required_results.py](scripts/ci/required_results.py)
- [scripts/ci/start_test_sshd.sh](scripts/ci/start_test_sshd.sh)
- [scripts/ci/test_sshd_container_setup.sh](scripts/ci/test_sshd_container_setup.sh)
- [tests/agent/test_subprocess_env_guard.py](tests/agent/test_subprocess_env_guard.py)
- [tests/ci/_gha_expr.py](tests/ci/_gha_expr.py)
- [tests/ci/test_check_catalog_cors.py](tests/ci/test_check_catalog_cors.py)
- [tests/ci/test_ci_concurrency_cancel.py](tests/ci/test_ci_concurrency_cancel.py)
- [tests/ci/test_classify_changes.py](tests/ci/test_classify_changes.py)
- [tests/ci/test_prompt_surface.py](tests/ci/test_prompt_surface.py)
- [tests/ci/test_required_results.py](tests/ci/test_required_results.py)
- [tests/ci/test_stable_release_commit_threading.py](tests/ci/test_stable_release_commit_threading.py)
- [tests/ci/test_update_ci_routing.py](tests/ci/test_update_ci_routing.py)
- [tests/ci/test_update_transitive_routing.py](tests/ci/test_update_transitive_routing.py)
- [tests/ci/workflow_steps.py](tests/ci/workflow_steps.py)
- [tests/hermes_cli/test_archive_safe.py](tests/hermes_cli/test_archive_safe.py)
- [tests/hermes_cli/test_bang_shell_mode.py](tests/hermes_cli/test_bang_shell_mode.py)
- [tests/scripts/test_check_public_surface.py](tests/scripts/test_check_public_surface.py)
- [tests/tools/test_docker_backend_real.py](tests/tools/test_docker_backend_real.py)
- [tests/tools/test_spawn_site_child_env.py](tests/tools/test_spawn_site_child_env.py)
- [tests/website/test_fetch_plugin_stars.py](tests/website/test_fetch_plugin_stars.py)
- [website/scripts/fetch-plugin-stars.py](website/scripts/fetch-plugin-stars.py)
- [website/scripts/prebuild.mjs](website/scripts/prebuild.mjs)

</details>



The Hermes Agent framework is supported by a comprehensive infrastructure and CI/CD system that ensures robust, portable deployment, secure and reproducible builds, and thorough automated testing. This infrastructure integrates container technology, Nix-based packaging, GitHub Actions workflows, and parallel test execution to maintain high code quality and streamline release management.

The infrastructure components work synergistically to enable reliable lifecycle management for AI agent operations across diverse environments and release scenarios. The resulting system supports Hermes' core capabilities such as skill self-improvement, environment orchestration, and process supervision, while safeguarding supply chain integrity and test isolation.

---

## 14.1 Docker Deployment

Hermes Agent is primarily containerized using Docker with a sophisticated multi-stage build process. A dedicated build stage compiles a pinned SQLite shared library version to avoid upstream WAL-reset corruption bugs present in Debian base images. This custom SQLite library is preferred at runtime to ensure stable and bug-free database operations `[Dockerfile:1-43]()`.

The runtime container employs `s6-overlay` as the init system (PID 1) to provide reliable UNIX signal handling, zombie process reaping, and supervision of multiple Hermes services, including the main agent, the dashboard service, and per-profile gateways. Environment variables like `PYTHONUNBUFFERED=1` and `PLAYWRIGHT_BROWSERS_PATH` are configured for correct Python logging behavior and chromium integration support `[Dockerfile:118-122]()`.

A key bootstrap step inside the container is the `docker/stage2-hook.sh` script. Executed by s6-overlay after the supervision tree is live but before user services start, it performs UID/GID remapping of the built-in `hermes` user according to container environment variables (`HERMES_UID`/`HERMES_GID` or their aliases). This approach replaces the unsupported practice of launching containers with arbitrary `--user` flags, which break s6-overlay supervision and volume permission management `[docker/stage2-hook.sh:1-18]()`, `[docker/stage2-hook.sh:26-140]()`.

Service management inside the container leverages `hermes_cli/service_manager.py`, which abstracts lifecycle operations over a `ServiceManager` protocol supporting systemd, launchd, Windows services, and the s6 service manager used internally by the container `[hermes_cli/service_manager.py:22-99]()`. Additionally, `hermes_cli/container_boot.py` implements reconciliation logic that runs on container startup to restore and align s6 per-profile gateway services with persistent profile configurations `[hermes_cli/container_boot.py:1-15]()`.

For in-depth details on the Docker image build, init system integration, stage2 hook logic, multi-container management, and in-container lifecycle control, see the child page [Docker Deployment](#14.1).

Sources:
`[Dockerfile:1-43]()`, `[Dockerfile:118-122]()`, `[docker/stage2-hook.sh:1-18]()`, `[docker/stage2-hook.sh:26-140]()`, `[hermes_cli/service_manager.py:22-99]()`, `[hermes_cli/container_boot.py:1-15]()`

---

## 14.2 CI/CD and Release Management

Hermes maintains a CI/CD pipeline orchestrated primarily via GitHub Actions workflows and change-classification scripts (`scripts/ci/classify_changes.py`), ensuring reliable build/test automation, auditability, and streamlined release management.

Key aspects of the CI/CD system include:
- **Change Classification & Orchestration:** The orchestrator `[.github/workflows/ci.yaml:1-62]()` invokes `scripts/ci/classify_changes.py` to route PR changes into targeted work lanes (`python`, `frontend`, `docker`, `nix`, `e2e`, `scan`, `deps`, etc.), preventing unnecessary execution of heavy test suites `[.github/workflows/ci.yaml:74-137]()`, `[scripts/ci/classify_changes.py:1-88]()`.
- **Linting and Typing:** The `[.github/workflows/lint.yml:1-47]()` workflow runs `ruff` and static analysis checks to perform Python code linting and type checks, including static analysis guards for Windows footguns, portable Bash shebangs, literal `/tmp` paths, and detached spawns `[.github/workflows/lint.yml:68-122]()`.
- **Test Runner Pipelines:** Parallel Python test slices are executed via `[.github/workflows/tests.yml:38-52]()` and `scripts/run_tests.sh`. OS-specific tests for macOS and Windows are handled by `[.github/workflows/tests-os.yml:76-107]()`.
- **Nix Packaging:** The `[.github/workflows/nix.yml:1-33]()` workflow performs `nix flake check` to build and validate all flake outputs, including the package, devShell, and various dependency checks `[.github/workflows/nix.yml:103-114]()`.
- **Release Automation:** Stable releases and deployments are governed by scripts and workflows such as `[.github/workflows/deploy-site.yml:1-51]()` for website deployment and skills index compilation `[.github/workflows/deploy-site.yml:85-132]()`.

For details on the CalVer release script, update fleet rollout, contributor audit, Nix packaging, and the security advisory system, see the child page [CI/CD and Release Management](#14.2).

Title: CI/CD Pipeline Workflow Integration
```mermaid
graph LR
  subgraph "CICDOrchestration"
    A["CommitOrPR"] --> B["scripts/ci/classify_changes.py"]
    B --> C[".github/workflows/ci.yaml"]
  end

  subgraph "WorkLanes"
    C -- "python:true" --> D[".github/workflows/lint.yml"]
    C -- "python:true,e2e:true" --> F[".github/workflows/tests.yml"]
    C -- "docker:true" --> G[".github/workflows/docker.yml"]
    C -- "nix:true" --> H[".github/workflows/nix.yml"]
    C -- "site:true" --> K[".github/workflows/deploy-site.yml"]
    C -- "desktop_updater:true" --> L[".github/workflows/tests-os.yml"]
  end

  subgraph "Delivery"
    F --> N["ReleaseAndDeployment"]
    G --> N
    H --> N
    K --> N
  end
```

Sources:
`[.github/workflows/ci.yaml:1-62]()`, `[.github/workflows/ci.yaml:74-137]()`, `[scripts/ci/classify_changes.py:1-88]()`, `[.github/workflows/lint.yml:1-47]()`, `[.github/workflows/lint.yml:68-122]()`, `[.github/workflows/tests.yml:38-52]()`, `[.github/workflows/tests-os.yml:76-107]()`, `[.github/workflows/nix.yml:1-33]()`, `[.github/workflows/nix.yml:103-114]()`, `[.github/workflows/deploy-site.yml:1-51]()`, `[.github/workflows/deploy-site.yml:85-132]()`

---

## 14.3 Testing Infrastructure

Hermes' testing infrastructure supports both Python and JavaScript/TypeScript codebases with rigorous isolation and performance optimization.

- The Python test suite resides under `tests/`, while JS/TS tests reside in `tests-js/`.
- The `tests/conftest.py` module enforces hermetic testing conditions by clearing credential environment variables and sandboxing `HERMES_HOME` to temporary directories per-test `[tests/conftest.py:1-46]`.
- Each Python test file runs in an isolated subprocess managed by the parallel runner `scripts/run_tests_parallel.py`, which bounds concurrency and avoids cross-file state leakage `[scripts/run_tests_parallel.py:1-109]`.
- End-to-end (E2E) tests are run by dedicated jobs in `[.github/workflows/tests.yml:144-149]()` and `[.github/workflows/tests-os.yml:48-68]()`.

For detailed documentation of test suite layout, hermetic fixtures, parallel runner scripts, conformance and perf-guard suites, install e2e harnesses, and JS/TS test setups, see the child page [Testing Infrastructure](#14.3).

Sources:
`[tests/conftest.py:1-46]()`, `[scripts/run_tests_parallel.py:1-109]()`, `[.github/workflows/tests.yml:144-149]()`, `[.github/workflows/tests-os.yml:48-68]()`

---

## Code to Entity Mapping: Natural Language to Code Entities

This diagram bridges key infrastructure concepts to their implementation files and scripts across the codebase.

Title: Infrastructure Code Entity Mapping
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_DOCKER["DockerContainerization"]
    NL_CICD["CICDOrchestration"]
    NL_TESTING["TestingInfrastructure"]
    NL_NIX["NixPackaging"]
  end

  subgraph "CodeEntitySpace"
    DF["Dockerfile"]
    HOOK["docker/stage2-hook.sh"]
    SVC["hermes_cli/service_manager.py"]
    
    CI[".github/workflows/ci.yaml"]
    CLASSIFIER["scripts/ci/classify_changes.py"]
    LINT[".github/workflows/lint.yml"]
    
    PARALLEL["scripts/run_tests_parallel.py"]
    RUNNER["scripts/run_tests.sh"]
    TESTS_OS[".github/workflows/tests-os.yml"]

    NIX_WF[".github/workflows/nix.yml"]
  end

  NL_DOCKER --> DF
  NL_DOCKER --> HOOK
  NL_DOCKER --> SVC

  NL_CICD --> CI
  NL_CICD --> CLASSIFIER
  NL_CICD --> LINT

  NL_TESTING --> PARALLEL
  NL_TESTING --> RUNNER
  NL_TESTING --> TESTS_OS

  NL_NIX --> NIX_WF
```

Sources:
`[Dockerfile:1-43]()`, `[docker/stage2-hook.sh:1-18]()`, `[hermes_cli/service_manager.py:22-99]()`, `[.github/workflows/ci.yaml:1-60]()`, `[scripts/ci/classify_changes.py:1-50]()`, `[.github/workflows/lint.yml:1-50]()`, `[scripts/run_tests_parallel.py:1-60]()`, `[scripts/run_tests.sh:1-50]()`, `[.github/workflows/tests-os.yml:1-50]()`, `[.github/workflows/nix.yml:1-50]()`

---

# Summary

Hermes Agent’s infrastructure and CI/CD system cohesively enable:
- **Portable and robust container deployment** using Docker with `s6-overlay` supervision, UID/GID mapping, and internal service management.
- **Strong CI/CD automation** via GitHub Actions with reproducible dependency installs, change classification, linting/typing enforcement, and static analysis checks.
- **Reliable and hermetic test execution** with per-file process isolation, parallel subprocess orchestration, and deterministic environment variables, covering Python, JavaScript/TypeScript, and E2E scenarios.
- **Reproducible Nix packaging** for consistent builds and environments.

For in-depth architecture, implementation details, configuration, and usage of these systems, follow the linked child pages:
- [Docker Deployment](#14.1)
- [CI/CD and Release Management](#14.2)
- [Testing Infrastructure](#14.3)

Sources:
`[Dockerfile:1-43]()`, `[docker/stage2-hook.sh:1-18]()`, `[hermes_cli/service_manager.py:22-99]()`, `[.github/workflows/ci.yaml:1-60]()`, `[scripts/ci/classify_changes.py:1-50]()`, `[.github/workflows/lint.yml:1-50]()`, `[scripts/run_tests_parallel.py:1-60]()`, `[scripts/run_tests.sh:1-50]()`

---

