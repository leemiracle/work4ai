<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 4 Testing Framework · fetched 2026-11-19 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/docs/core-concepts/operators.rst](airflow-core/docs/core-concepts/operators.rst)
- [airflow-core/docs/howto/define-extra-link.rst](airflow-core/docs/howto/define-extra-link.rst)
- [airflow-core/docs/howto/sla-to-deadlines.rst](airflow-core/docs/howto/sla-to-deadlines.rst)
- [airflow-core/docs/howto/timetable.rst](airflow-core/docs/howto/timetable.rst)
- [devel-common/src/tests_common/pytest_plugin.py](devel-common/src/tests_common/pytest_plugin.py)
- [providers/common/compat/src/airflow/providers/common/compat/standard/operators.py](providers/common/compat/src/airflow/providers/common/compat/standard/operators.py)
- [providers/common/compat/src/airflow/providers/common/compat/version_compat.py](providers/common/compat/src/airflow/providers/common/compat/version_compat.py)
- [providers/standard/docs/operators/bash.rst](providers/standard/docs/operators/bash.rst)
- [providers/standard/docs/operators/python.rst](providers/standard/docs/operators/python.rst)
- [providers/standard/docs/sensors/python.rst](providers/standard/docs/sensors/python.rst)
- [providers/standard/src/airflow/providers/standard/example_dags/example_bash_decorator.py](providers/standard/src/airflow/providers/standard/example_dags/example_bash_decorator.py)
- [providers/standard/src/airflow/providers/standard/example_dags/example_bash_operator.py](providers/standard/src/airflow/providers/standard/example_dags/example_bash_operator.py)
- [providers/standard/src/airflow/providers/standard/example_dags/example_python_decorator.py](providers/standard/src/airflow/providers/standard/example_dags/example_python_decorator.py)
- [providers/standard/src/airflow/providers/standard/example_dags/example_python_operator.py](providers/standard/src/airflow/providers/standard/example_dags/example_python_operator.py)
- [providers/standard/src/airflow/providers/standard/operators/python.py](providers/standard/src/airflow/providers/standard/operators/python.py)
- [providers/standard/src/airflow/providers/standard/utils/python_virtualenv.py](providers/standard/src/airflow/providers/standard/utils/python_virtualenv.py)
- [providers/standard/src/airflow/providers/standard/utils/python_virtualenv_script.jinja2](providers/standard/src/airflow/providers/standard/utils/python_virtualenv_script.jinja2)
- [providers/standard/tests/unit/standard/decorators/test_python.py](providers/standard/tests/unit/standard/decorators/test_python.py)
- [providers/standard/tests/unit/standard/operators/test_python.py](providers/standard/tests/unit/standard/operators/test_python.py)
- [providers/standard/tests/unit/standard/utils/test_python_virtualenv.py](providers/standard/tests/unit/standard/utils/test_python_virtualenv.py)
- [scripts/ci/prek/check_example_dag_shell_commands.py](scripts/ci/prek/check_example_dag_shell_commands.py)
- [scripts/tests/ci/prek/test_check_example_dag_shell_commands.py](scripts/tests/ci/prek/test_check_example_dag_shell_commands.py)
- [task-sdk/src/airflow/sdk/bases/decorator.py](task-sdk/src/airflow/sdk/bases/decorator.py)
- [task-sdk/tests/task_sdk/bases/test_decorator.py](task-sdk/tests/task_sdk/bases/test_decorator.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Apache Airflow's testing strategy, encompassing unit tests, integration tests, provider tests, system tests, and end-to-end (E2E) tests. It outlines the overall test infrastructure, organization, and key components.

As a parent page, this document gives a high-level summary of the testing framework. Detailed technical implementations are covered in the following child pages:

- **Test Execution and Matrix Strategy (#4.1)** — For details on test execution modes (parallel, xdist, sequential), pytest configuration, test matrices, and devel-common plugins, see [Test Execution and Matrix Strategy](#4.1).
- **Provider Compatibility Testing (#4.2)** — For details on provider test selection, compatibility matrices across Airflow versions, and install/verify workflows, see [Provider Compatibility Testing (#4.2)]().
- **Kubernetes and Helm Testing (#4.3)** — For details on Helm chart testing, Kubernetes integration tests, KEDA autoscaling tests, and multi-language SDK coordinator integration tests, see [Kubernetes and Helm Testing (#4.3)]().

Sources:
- [devel-common/src/tests_common/pytest_plugin.py:78-145]()

---

## Test Infrastructure and Configuration

Airflow's testing framework centers on the `pytest` test runner, extended with custom plugins to tailor testing for the Airflow ecosystem. The Breeze CLI tool orchestrates test environment preparation, image builds, and test execution, providing a unified interface for developers and CI pipelines.

### Core Pytest Plugin and Environment Setup

A foundational component of the test infrastructure is the custom pytest plugin implemented in `devel-common/src/tests_common/pytest_plugin.py`. Its responsibilities include:

- **Preventing Premature Airflow Import:** The plugin guards against importing Airflow too early, which would lock in configuration and break test isolation [devel-common/src/tests_common/pytest_plugin.py:78-81]().
- **Environment Variable Sanitization:** It clears environment variables that could interfere with tests while preserving essential ones (such as `sql_alchemy_conn` and broker configurations) for integration tests [devel-common/src/tests_common/pytest_plugin.py:89-118]().
- **Database Test Modes:** Detects command-line flags `--skip-db-tests` and `--run-db-tests-only` to selectively disable or enable database integration tests [devel-common/src/tests_common/pytest_plugin.py:128-145]().

Sources:
- [devel-common/src/tests_common/pytest_plugin.py:78-145]()

---

## Test Categories and Organization

Airflow tests cover multiple layers of the system, ranging from isolated unit tests to multi-service integration and end-to-end tests. The following diagram maps high-level test categories to code locations and components involved in their execution:

```mermaid
graph TD
  subgraph airflow_breeze
    B_CMD["testing_commands.py"]
    SEL_CHK["selective_checks.py"]
  end

  subgraph airflow_core_and_sdk
    CORE_UNIT["airflow-core/tests/unit/"]
    SDK_TESTS["task-sdk/tests/"]
  end

  subgraph integration_and_e2e
    E2E_TESTS["airflow-e2e-tests/"]
    DOCKER_TESTS["docker-tests/"]
  end

  subgraph providers
    PROVIDERS_TESTS["providers/*/tests/"]
  end

  B_CMD --> SEL_CHK
  SEL_CHK --> CORE_UNIT
  SEL_CHK --> SDK_TESTS
  SEL_CHK --> E2E_TESTS
  SEL_CHK --> PROVIDERS_TESTS
```

Sources:  
- [devel-common/src/tests_common/pytest_plugin.py:78-145]()

---

## Selective Testing Strategy

To minimize CI run time and resources, Airflow leverages file-change-based selective testing via `dev/breeze/src/airflow_breeze/utils/selective_checks.py`. Changes touching core or critical files trigger full matrix runs, while targeted changes run specific subsets.

```mermaid
flowchart TD
  CHANGED["ChangedFiles"] --> SELECTIVE["SelectiveChecks"]
  SELECTIVE --> CORE["CoreChanges"]
  SELECTIVE --> PROV["ProviderChanges"]
  SELECTIVE --> SDK["TaskSdkChanges"]

  CORE --> FULL["RunFullMatrix"]
  PROV --> PROVIDER_RUN["RunProviderTests"]
  SDK --> SDK_RUN["RunTaskSdkTests"]
```

Sources:
- [devel-common/src/tests_common/pytest_plugin.py:78-145]()

---

## Links to Child Pages

- **[Test Execution and Matrix Strategy](#4.1)**: Details on pytest execution modes, pytest configuration, and test matrices. Covers the `devel-common` pytest plugin and test utilities.
- **[Provider Compatibility Testing](#4.2)**: Explains provider test selection, compatibility matrices across Airflow versions, and install/verify workflows.
- **[Kubernetes and Helm Testing](#4.3)**: Documents Helm chart testing, Kubernetes integration tests, KEDA autoscaling tests, and multi-language SDK coordinator system tests.

Sources:  
- [devel-common/src/tests_common/pytest_plugin.py:78-145]()

---

