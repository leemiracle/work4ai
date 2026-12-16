<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 2 Development Environment · fetched 2026-11-19 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/breeze/action.yml](.github/actions/breeze/action.yml)
- [.github/actions/install-prek/action.yml](.github/actions/install-prek/action.yml)
- [.github/workflows/basic-tests.yml](.github/workflows/basic-tests.yml)
- [.github/workflows/release_dockerhub_image.yml](.github/workflows/release_dockerhub_image.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Dockerfile.ci](Dockerfile.ci)
- [airflow-core/docs/best-practices.rst](airflow-core/docs/best-practices.rst)
- [airflow-core/docs/security/vulnerabilities-in-3rd-party-dependencies.rst](airflow-core/docs/security/vulnerabilities-in-3rd-party-dependencies.rst)
- [contributing-docs/03_contributors_quick_start.rst](contributing-docs/03_contributors_quick_start.rst)
- [contributing-docs/03a_contributors_quick_start_beginners.rst](contributing-docs/03a_contributors_quick_start_beginners.rst)
- [contributing-docs/28_example_dag_review_checklist.rst](contributing-docs/28_example_dag_review_checklist.rst)
- [contributing-docs/mprocs/MPROCS_QUICK_REFERENCE.md](contributing-docs/mprocs/MPROCS_QUICK_REFERENCE.md)
- [contributing-docs/quick-start-ide/contributors_quick_start_gitpod.rst](contributing-docs/quick-start-ide/contributors_quick_start_gitpod.rst)
- [contributing-docs/testing/airflow_e2e_tests.rst](contributing-docs/testing/airflow_e2e_tests.rst)
- [contributing-docs/testing/dag_testing.rst](contributing-docs/testing/dag_testing.rst)
- [contributing-docs/testing/k8s_tests.rst](contributing-docs/testing/k8s_tests.rst)
- [dev/breeze/doc/01_installation.rst](dev/breeze/doc/01_installation.rst)
- [dev/breeze/doc/03_developer_tasks.rst](dev/breeze/doc/03_developer_tasks.rst)
- [dev/breeze/doc/05_test_commands.rst](dev/breeze/doc/05_test_commands.rst)
- [dev/breeze/doc/adr/0016-use-uv-tool-to-install-breeze.md](dev/breeze/doc/adr/0016-use-uv-tool-to-install-breeze.md)
- [dev/breeze/doc/adr/0017-use-uvx-to-run-breeze-from-local-sources.md](dev/breeze/doc/adr/0017-use-uvx-to-run-breeze-from-local-sources.md)
- [dev/breeze/doc/ci/02_images.md](dev/breeze/doc/ci/02_images.md)
- [dev/breeze/pyproject.toml](dev/breeze/pyproject.toml)
- [dev/breeze/src/airflow_breeze/commands/kubernetes_kustomize_commands.py](dev/breeze/src/airflow_breeze/commands/kubernetes_kustomize_commands.py)
- [dev/breeze/src/airflow_breeze/commands/release_management_commands.py](dev/breeze/src/airflow_breeze/commands/release_management_commands.py)
- [dev/breeze/src/airflow_breeze/commands/verify_commands.py](dev/breeze/src/airflow_breeze/commands/verify_commands.py)
- [dev/breeze/src/airflow_breeze/global_constants.py](dev/breeze/src/airflow_breeze/global_constants.py)
- [dev/breeze/src/airflow_breeze/utils/kubernetes_utils.py](dev/breeze/src/airflow_breeze/utils/kubernetes_utils.py)
- [dev/breeze/src/airflow_breeze/utils/reinstall.py](dev/breeze/src/airflow_breeze/utils/reinstall.py)
- [dev/breeze/src/airflow_breeze/utils/visuals.py](dev/breeze/src/airflow_breeze/utils/visuals.py)
- [dev/breeze/tests/test_kubernetes_commands.py](dev/breeze/tests/test_kubernetes_commands.py)
- [dev/breeze/tests/test_kubernetes_kustomize_commands.py](dev/breeze/tests/test_kubernetes_kustomize_commands.py)
- [dev/breeze/tests/test_kubernetes_utils.py](dev/breeze/tests/test_kubernetes_utils.py)
- [dev/breeze/tests/test_shim_version_check.py](dev/breeze/tests/test_shim_version_check.py)
- [dev/breeze/tests/test_verify_commands.py](dev/breeze/tests/test_verify_commands.py)
- [dev/breeze/uv.lock](dev/breeze/uv.lock)
- [devel-common/pyproject.toml](devel-common/pyproject.toml)
- [providers/standard/src/airflow/providers/standard/example_dags/example_measurement_correction_decorator.py](providers/standard/src/airflow/providers/standard/example_dags/example_measurement_correction_decorator.py)
- [providers/standard/src/airflow/providers/standard/example_dags/example_measurement_correction_operator.py](providers/standard/src/airflow/providers/standard/example_dags/example_measurement_correction_operator.py)
- [pyproject.toml](pyproject.toml)
- [scripts/ci/prek/check_imports_in_providers.py](scripts/ci/prek/check_imports_in_providers.py)
- [scripts/ci/prek/ruff_format.py](scripts/ci/prek/ruff_format.py)
- [scripts/tools/setup_breeze](scripts/tools/setup_breeze)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level overview of the development environment for Apache Airflow, outlining the primary tools, container images, static checks, and packaging systems used across developer workstations and CI pipelines. The development environment standardizes Python runtimes, dependency management, and code validation to ensure high reproducibility.

The core components of the development environment include:
- **Breeze CLI Tool (`dev/breeze/`)**: The containerized developer orchestration tool. For details, see [Breeze CLI Tool](#2.1).
- **Docker Images (`Dockerfile.ci`, `Dockerfile`)**: Container definitions for testing and production deployment. For details, see [Docker Images (CI and Production)](#2.2).
- **Static Code Checks and `prek` (`.pre-commit-config.yaml`)**: Code quality, formatting, and license enforcement hooks. For details, see [Static Code Checks and prek](#2.3).
- **Build System and Package Management (`pyproject.toml`, `uv.lock`)**: Dependency resolution and distribution building via `uv` and `hatchling`. For details, see [Build System and Package Management](#2.4).

Sources: [pyproject.toml:18-27](), [dev/breeze/uv.lock:32-65](), [Dockerfile.ci:1-35]()

---

## Development Environment Architecture

```mermaid
graph TB
subgraph "DeveloperWorkstation"
    DEV_SOURCES["AIRFLOW_ROOT_PATH\n(/opt/airflow)"]
    BREEZE_CLI["airflow_breeze\n(dev/breeze/)"]
    UV_TOOL["uv\nPackage_Manager"]
    PREK_TOOL["prek\nHook_Manager"]
end

subgraph "ContainerImages"
    CI_IMAGE["Dockerfile.ci\n(CI_Image)"]
    PROD_IMAGE["Dockerfile\n(Production_Image)"]
    BUILD_SCRIPTS["scripts/docker/\n(Shared_Build_Scripts)"]
end

subgraph "ConfigurationFiles"
    PYPROJECT_ROOT["pyproject.toml\nRoot_Config"]
    PYPROJECT_BREEZE["dev/breeze/pyproject.toml\nBreeze_Config"]
    UV_LOCK_ROOT["uv.lock\nLocked_Dependencies"]
    PREK_CONFIG[".pre-commit-config.yaml\nHook_Config"]
end

subgraph "AutomationAndSetup"
    SETUP_BREEZE["scripts/tools/setup_breeze\nInit_Script"]
    CI_ACTION[".github/actions/breeze/action.yml\nCI_Breeze_Installer"]
end

BREEZE_CLI --> UV_TOOL
BREEZE_CLI --> CI_IMAGE
BREEZE_CLI --> PROD_IMAGE
SETUP_BREEZE --> UV_TOOL
SETUP_BREEZE --> BREEZE_CLI
CI_ACTION --> UV_TOOL
CI_ACTION --> BREEZE_CLI

UV_TOOL --> PYPROJECT_BREEZE
UV_TOOL --> UV_LOCK_ROOT

PREK_TOOL --> PREK_CONFIG

CI_IMAGE --> BUILD_SCRIPTS
PROD_IMAGE --> BUILD_SCRIPTS
CI_IMAGE --> DEV_SOURCES
```

*Development Environment Component Relationships*

Sources: [.pre-commit-config.yaml:18-25](), [dev/breeze/uv.lock:32-65](), [Dockerfile.ci:1-40](), [Dockerfile:1-45]()

---

## 2.1. Breeze CLI Tool

The Breeze CLI tool (`dev/breeze/`) manages local development containers, database services, and test execution environments. Implemented as a Click-based application (`airflow_breeze`), Breeze automates image building, shell entrypoints, and test suites across multiple Python versions and backends. 

For detailed information on building images, running tests, and managing releases via Breeze, see [Breeze CLI Tool](#2.1).

Sources: [dev/breeze/uv.lock:32-65](), [dev/breeze/src/airflow_breeze/commands/release_management_commands.py:1-50]()

---

## 2.2. Docker Images (CI and Production)

Airflow maintains two principal Docker architectures: `Dockerfile.ci` for testing and development, and `Dockerfile` for production deployments [dev/breeze/doc/ci/02_images.md:40-50](). The CI image bundles all development dependencies for rapid testing, whereas the production image uses a multi-stage build (`airflow-build-image` to `main`) to strip build essentials and minimize image footprint [Dockerfile:23-38](), [dev/breeze/doc/ci/02_images.md:53-68]().

```mermaid
graph LR
subgraph "CIImage[Dockerfile.ci]"
    CI_SCRIPTS["install_os_dependencies.sh\n(Inlined_Scripts)"]
    CI_MAIN["Base_Python_Image\n(ghcr.io/apache/airflow/base/python)"]
    CI_DEV["CI_Container_Runtime\n(All_Dev_Deps)"]
end

subgraph "ProductionImage[Dockerfile]"
    PROD_BUILD["airflow-build-image\n(Build_Essentials)"]
    PROD_VENV["Virtualenv\n(${HOME}/.local)"]
    PROD_RUNTIME["main\n(Runtime_Optimized)"]
end

CI_SCRIPTS --> CI_MAIN
CI_MAIN --> CI_DEV

PROD_BUILD --> PROD_VENV
PROD_VENV --> PROD_RUNTIME
```

*Docker Build Architecture and Stages*

For details on multi-stage builds, stack documentation, and container tests, see [Docker Images (CI and Production)](#2.2).

Sources: [Dockerfile.ci:1-40](), [Dockerfile:23-38](), [dev/breeze/doc/ci/02_images.md:40-83]()

---

## 2.3. Static Code Checks and prek

Static code analysis and architectural enforcement rely on the `prek` pre-commit framework configured via `.pre-commit-config.yaml` [.pre-commit-config.yaml:18-35](). Hooks enforce formatting, type checking, and linting via tools such as `ruff`, `mypy`, and `yamllint`, alongside license header verification [.pre-commit-config.yaml:72-195](). Custom hooks also validate import boundaries across packages.

For details on hook configurations, pre-commit environments, and quality checks, see [Static Code Checks and prek](#2.3).

Sources: [.pre-commit-config.yaml:18-195](), [.github/actions/install-prek/action.yml:19-35]()

---

## 2.4. Build System and Package Management

Airflow uses `uv` for high-performance dependency resolution and `hatchling` as its build backend [pyproject.toml:18-27](). Pinned dependency locks are maintained in `uv.lock` for core packages and `dev/breeze/uv.lock` for Breeze tools [dev/breeze/uv.lock:32-65](), [uv.lock:1-10]() [devel-common/pyproject.toml:18-25](). Shared libraries handle common development code across boundaries [devel-common/pyproject.toml:22-45]().

```mermaid
graph TD
    AIRFLOW_CORE["apache-airflow-core"]
    AIRFLOW_TASK_SDK["apache-airflow-task-sdk"]
    AIRFLOW_PROVIDERS["apache-airflow-providers-*"]
    AIRFLOW_DIST["apache-airflow\n(Root Package)"]

    AIRFLOW_DIST --> AIRFLOW_CORE
    AIRFLOW_DIST --> AIRFLOW_TASK_SDK
    AIRFLOW_DIST --> AIRFLOW_PROVIDERS

    UV_LOCK_ROOT["uv.lock\n(Root Dependencies)"]
    UV_LOCK_BREEZE["dev/breeze/uv.lock\n(Breeze CLI Dependencies)"]

    UV_LOCK_ROOT --> AIRFLOW_DIST
    UV_LOCK_ROOT --> AIRFLOW_CORE
    UV_LOCK_ROOT --> AIRFLOW_TASK_SDK
    UV_LOCK_ROOT --> AIRFLOW_PROVIDERS

    UV_LOCK_BREEZE --> "apache-airflow-breeze"
```

*Dependency Resolution and Package Structure*

For details on `uv` vs `pip`, `pyproject.toml` configuration, hatch distributions, and vendoring, see [Build System and Package Management](#2.4).

Sources: [pyproject.toml:18-64](), [uv.lock:1-10](), [dev/breeze/uv.lock:32-65](), [devel-common/pyproject.toml:18-45]()

---

## Summary

The Apache Airflow development environment integrates containerized execution via Breeze, optimized CI/prod Dockerfiles, rigorous static analysis through `prek`, and deterministic dependency management via `uv`. 

For comprehensive documentation on each major tool or workflow, consult the child pages:
- [Breeze CLI Tool](#2.1)
- [Docker Images (CI and Production)](#2.2)
- [Static Code Checks and prek](#2.3)
- [Build System and Package Management](#2.4)

Sources: [pyproject.toml:18-27](), [Dockerfile.ci:1-40](), [.pre-commit-config.yaml:18-35](), [dev/breeze/uv.lock:32-65]()

---

