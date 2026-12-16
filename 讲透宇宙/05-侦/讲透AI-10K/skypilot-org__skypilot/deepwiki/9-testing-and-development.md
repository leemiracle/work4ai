<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 9 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/generate_pipeline.py](.buildkite/generate_pipeline.py)
- [.github/workflows/compile-protos-check.yml](.github/workflows/compile-protos-check.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/pytest-generic.yml](.github/workflows/pytest-generic.yml)
- [.github/workflows/pytest-optimizer.yml](.github/workflows/pytest-optimizer.yml)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [format.sh](format.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [sky/adaptors/ibm.py](sky/adaptors/ibm.py)
- [sky/skylet/providers/ibm/__init__.py](sky/skylet/providers/ibm/__init__.py)
- [sky/skylet/providers/ibm/node_provider.py](sky/skylet/providers/ibm/node_provider.py)
- [sky/skylet/providers/ibm/utils.py](sky/skylet/providers/ibm/utils.py)
- [sky/skylet/providers/ibm/vpc_provider.py](sky/skylet/providers/ibm/vpc_provider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/mypy_files.txt](tests/mypy_files.txt)
- [tests/smoke_tests/smoke_tests_utils.py](tests/smoke_tests/smoke_tests_utils.py)
- [tests/smoke_tests/test_basic.py](tests/smoke_tests/test_basic.py)
- [tests/smoke_tests/test_cluster_job.py](tests/smoke_tests/test_cluster_job.py)
- [tests/smoke_tests/test_images.py](tests/smoke_tests/test_images.py)
- [tests/smoke_tests/test_managed_job.py](tests/smoke_tests/test_managed_job.py)
- [tests/smoke_tests/test_mount_and_storage.py](tests/smoke_tests/test_mount_and_storage.py)
- [tests/smoke_tests/test_region_and_zone.py](tests/smoke_tests/test_region_and_zone.py)
- [tests/smoke_tests/test_sky_serve.py](tests/smoke_tests/test_sky_serve.py)
- [tests/test_optimizer_dryruns.py](tests/test_optimizer_dryruns.py)
- [tests/test_yamls/test_storage_mounting.yaml.j2](tests/test_yamls/test_storage_mounting.yaml.j2)
- [tests/unit_tests/test_resources.py](tests/unit_tests/test_resources.py)

</details>



This page provides a high-level overview of the SkyPilot testing infrastructure, development workflows, and CI/CD pipelines. It is designed to guide developers on how to run tests locally, understand automated verification processes, and contribute code to the repository.

## Testing Infrastructure

SkyPilot employs a comprehensive testing suite primarily based on the `pytest` framework. The infrastructure is designed to validate functionality across a wide array of cloud providers, ranging from basic CLI operations to complex multi-cloud managed jobs and model serving.

### Core Testing Components

The testing system is organized into several distinct layers:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| **Smoke Tests** | End-to-end tests that launch real clusters on clouds to verify core workflows. | `tests/smoke_tests/` |
| **Unit Tests** | Fast, isolated tests for internal logic, utilities, and parsers. | `tests/unit_tests/` |
| **Dry Run Tests** | Validates the optimizer and resource parsing without provisioning real VMs. | [tests/test_optimizer_dryruns.py:21-30]() |
| **Test Utilities** | Shared helper functions for cluster naming, status waiting, and command execution. | [tests/smoke_tests/smoke_tests_utils.py:1-45]() |
| **Fixtures** | Global setup/teardown logic, including request-level cache clearing and mock backends. | [tests/conftest.py:52-58]() |

### Test Mapping: Logic to Entities

The following diagram bridges the gap between natural language testing concepts and the specific code entities that implement them.

**Testing Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "TestDefinitionSpace"
        T_Class["Test (NamedTuple)"]
        T_Basic["test_basic.py"]
        T_Jobs["test_cluster_job.py"]
        T_Serve["test_sky_serve.py"]
    end

    subgraph "ExecutionUtilitySpace"
        R_One["run_one_test()"]
        W_Cluster["get_cmd_wait_until_cluster_status_contains()"]
        W_Job["get_cmd_wait_until_managed_job_status_contains_matching_job_name()"]
        S_Config["LOW_CONTROLLER_RESOURCE_ENV"]
    end

    subgraph "EnvironmentSpace"
        C_Fixture["_clear_request_level_cache()"]
        D_Utils["docker_utils"]
        L_Res["LOW_RESOURCE_ARG"]
    end

    T_Basic --> T_Class
    T_Jobs --> T_Class
    T_Class --> R_One
    R_One --> W_Cluster
    R_One --> W_Job
    R_One --> S_Config
    S_Config --> C_Fixture
    R_One --> L_Res
```
Sources: [tests/smoke_tests/smoke_tests_utils.py:181-188](), [tests/smoke_tests/smoke_tests_utils.py:68-72](), [tests/conftest.py:52-58](), [tests/smoke_tests/smoke_tests_utils.py:73-75]()

For detailed documentation on running tests locally, using markers, and understanding the `Test` utility class, see **[Testing Infrastructure](#9.1)**.

## CI/CD Pipeline

SkyPilot utilizes a sophisticated CI/CD pipeline to ensure stability across its supported cloud ecosystem. The pipeline is split between GitHub Actions for lightweight checks and Buildkite for resource-heavy smoke tests.

### Pipeline Workflow

1.  **Static Analysis & Unit Tests**: GitHub Actions runs `pylint`, `mypy`, and unit tests on every PR [ .github/workflows/pylint.yml:1-41](), [.github/workflows/pytest.yml:1-43]().
2.  **Dynamic Pipeline Generation**: A dedicated script, `generate_pipeline.py`, inspects the codebase and test markers to create a custom Buildkite pipeline [ .buildkite/generate_pipeline.py:1-22]().
3.  **Parallel Smoke Testing**: Buildkite agents execute smoke tests in parallel across different "queues" (e.g., `generic_cloud`, `eks`, `gke`, `kind`) to minimize execution time [ .buildkite/generate_pipeline.py:45-75]().

### CI/CD Component Architecture

The following diagram shows how the CI/CD system associates pipeline stages with the scripts and configurations that drive them.

**CI/CD Pipeline Architecture**
```mermaid
graph LR
    subgraph "GitHubActions"
        PYL["pylint.yml"]
        PYT["pytest.yml"]
    end

    subgraph "Buildkite"
        GEN["generate_pipeline.py"]
        Q_GEN["QUEUE_GENERIC_CLOUD"]
        Q_K8S["QUEUE_KIND / QUEUE_EKS"]
    end

    subgraph "Configuration"
        C_MAP["CLOUD_QUEUE_MAP"]
        C_CONF["all_clouds_in_smoke_tests"]
    end

    PYT --> GEN
    GEN --> C_MAP
    C_MAP --> Q_GEN
    C_MAP --> Q_K8S
    GEN --> C_CONF
```
Sources: [.buildkite/generate_pipeline.py:66-75](), [.github/workflows/pytest.yml:15-43](), [tests/conftest.py:77-105]()

### Key CI/CD Files
*   **Pipeline Generator**: `generate_pipeline.py` maps clouds like `aws`, `gcp`, and `kubernetes` to specific Buildkite queues [.buildkite/generate_pipeline.py:66-75]().
*   **Test Matrix**: `pytest.yml` defines the matrix for running unit tests and CLI tests across different groups to optimize resource usage [.github/workflows/pytest.yml:17-42]().
*   **Cloud Config**: `conftest.py` defines the `all_clouds_in_smoke_tests` list and `cloud_to_pytest_keyword` mapping used to gate which tests run in CI [.tests/conftest.py:77-139]().

For details on the Buildkite integration, agent queues, and the release process, see **[CI/CD Pipeline](#9.2)**.

## Development Workflows

### Setting Up for Development
Developers should install SkyPilot in editable mode with all dependencies to ensure a consistent environment:
```bash
pip install -e ".[all]"
```

### Common Commands
*   **Run Unit Tests**: `pytest tests/unit_tests` [.github/workflows/pytest.yml:22-22]()
*   **Run Specific Smoke Test**: `pytest tests/smoke_tests/test_basic.py::test_minimal --aws` [tests/smoke_tests/test_basic.py:14-17]()
*   **Terminate on Failure**: Use `--terminate-on-failure` (enabled by default in some configurations) to clean up cloud resources if a smoke test fails [tests/smoke_tests/test_basic.py:8](), [tests/conftest.py:177-181]().
*   **Dry Run Validation**: Use `dryrun=True` in `sky.launch` to validate resource requirements without provisioning [tests/test_optimizer_dryruns.py:81-81]().

### Resource Management
To keep development costs low, smoke tests use the `LOW_RESOURCE_ARG` (e.g., `--cpus 2+ --memory 4+`) by default [tests/smoke_tests/smoke_tests_utils.py:68-72](). Managed jobs tests often override controller resources using `LOW_CONTROLLER_RESOURCE_ENV` to run on smaller instances [tests/smoke_tests/smoke_tests_utils.py:73-75]().

Sources: [tests/smoke_tests/smoke_tests_utils.py:68-75](), [tests/smoke_tests/test_basic.py:1-20](), [tests/conftest.py:177-185](), [tests/test_optimizer_dryruns.py:81-81]()

---

