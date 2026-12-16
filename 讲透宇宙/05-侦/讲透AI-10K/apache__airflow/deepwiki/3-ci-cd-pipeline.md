<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 3 CI/CD Pipeline · fetched 2026-11-19 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/additional-prod-image-tests.yml](.github/workflows/additional-prod-image-tests.yml)
- [.github/workflows/airflow-e2e-tests.yml](.github/workflows/airflow-e2e-tests.yml)
- [.github/workflows/asf-allowlist-check.yml](.github/workflows/asf-allowlist-check.yml)
- [.github/workflows/automatic-backport.yml](.github/workflows/automatic-backport.yml)
- [.github/workflows/ci-amd.yml](.github/workflows/ci-amd.yml)
- [.github/workflows/ci-arm.yml](.github/workflows/ci-arm.yml)
- [.github/workflows/ci-image-build.yml](.github/workflows/ci-image-build.yml)
- [.github/workflows/ci-image-checks.yml](.github/workflows/ci-image-checks.yml)
- [.github/workflows/ci-notification.yml](.github/workflows/ci-notification.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/e2e-flaky-tests-report.yml](.github/workflows/e2e-flaky-tests-report.yml)
- [.github/workflows/generate-constraints.yml](.github/workflows/generate-constraints.yml)
- [.github/workflows/java-sdk-dependabot-verification-metadata.yml](.github/workflows/java-sdk-dependabot-verification-metadata.yml)
- [.github/workflows/java-sdk-dependency-security.yml](.github/workflows/java-sdk-dependency-security.yml)
- [.github/workflows/java-sdk-release-verify.yml](.github/workflows/java-sdk-release-verify.yml)
- [.github/workflows/k8s-tests.yml](.github/workflows/k8s-tests.yml)
- [.github/workflows/milestone-tag-assistant.yml](.github/workflows/milestone-tag-assistant.yml)
- [.github/workflows/notify-uv-lock-conflicts.yml](.github/workflows/notify-uv-lock-conflicts.yml)
- [.github/workflows/prod-image-build.yml](.github/workflows/prod-image-build.yml)
- [.github/workflows/publish-docs-to-s3.yml](.github/workflows/publish-docs-to-s3.yml)
- [.github/workflows/registry-backfill.yml](.github/workflows/registry-backfill.yml)
- [.github/workflows/registry-build.yml](.github/workflows/registry-build.yml)
- [.github/workflows/registry-tests.yml](.github/workflows/registry-tests.yml)
- [.github/workflows/scheduled-verify-release-calendar.yml](.github/workflows/scheduled-verify-release-calendar.yml)
- [.github/workflows/test-providers.yml](.github/workflows/test-providers.yml)
- [.github/workflows/ui-e2e-tests.yml](.github/workflows/ui-e2e-tests.yml)
- [airflow-e2e-tests/tests/airflow_e2e_tests/basic_tests/test_task_loops.py](airflow-e2e-tests/tests/airflow_e2e_tests/basic_tests/test_task_loops.py)
- [airflow-e2e-tests/tests/airflow_e2e_tests/conftest.py](airflow-e2e-tests/tests/airflow_e2e_tests/conftest.py)
- [airflow-e2e-tests/tests/airflow_e2e_tests/constants.py](airflow-e2e-tests/tests/airflow_e2e_tests/constants.py)
- [airflow-e2e-tests/tests/airflow_e2e_tests/dags/example_task_loop_test.py](airflow-e2e-tests/tests/airflow_e2e_tests/dags/example_task_loop_test.py)
- [airflow-e2e-tests/tests/airflow_e2e_tests/e2e_test_utils/clients.py](airflow-e2e-tests/tests/airflow_e2e_tests/e2e_test_utils/clients.py)
- [dev/breeze/doc/ci/04_selective_checks.md](dev/breeze/doc/ci/04_selective_checks.md)
- [dev/breeze/doc/images/output_testing_airflow-e2e-tests.svg](dev/breeze/doc/images/output_testing_airflow-e2e-tests.svg)
- [dev/breeze/doc/images/output_testing_airflow-e2e-tests.txt](dev/breeze/doc/images/output_testing_airflow-e2e-tests.txt)
- [dev/breeze/src/airflow_breeze/commands/testing_commands.py](dev/breeze/src/airflow_breeze/commands/testing_commands.py)
- [dev/breeze/src/airflow_breeze/utils/selective_checks.py](dev/breeze/src/airflow_breeze/utils/selective_checks.py)
- [dev/breeze/src/airflow_breeze/utils/verification_plan.py](dev/breeze/src/airflow_breeze/utils/verification_plan.py)
- [dev/breeze/tests/test_selective_checks.py](dev/breeze/tests/test_selective_checks.py)
- [dev/breeze/tests/test_verification_plan.py](dev/breeze/tests/test_verification_plan.py)

</details>



This document describes the continuous integration and deployment pipeline for Apache Airflow, focusing on the high-level overview of the GitHub Actions-based CI/CD system. The pipeline orchestrates builds, tests, caching, and release automation in a resource-efficient manner by leveraging selective testing and sophisticated image handling. For detailed technical coverage, see the child pages linked below.

## Overview

Apache Airflow's CI/CD pipeline is built on top of GitHub Actions, integrating tightly with the Breeze CLI tool to manage running tests, building Docker images, and publishing documentation or releases. The pipeline dynamically adjusts what to run based on the nature of code changes, branch context, and target platform, optimizing both cost and feedback speed.

Key features include:
- Distinct workflows targeting AMD64 and ARM64 architectures [.github/workflows/ci-amd.yml:19-49](), [.github/workflows/ci-arm.yml:19-39]().
- Selective execution logic analyzing changed files to run only relevant tests and builds [dev/breeze/src/airflow_breeze/utils/selective_checks.py:18-170]().
- Multiple Docker image build types with aggressive caching.
- Automated dependency constraints generation and validation.
- Documentation and provider registry automation [.github/workflows/publish-docs-to-s3.yml:19-74](), [.github/workflows/registry-build.yml:19-41]().
- Slack notifications for CI job status updates [.github/workflows/ci-notification.yml:19-34]().

Sources: [.github/workflows/ci-amd.yml:19-49](), [.github/workflows/ci-arm.yml:19-39](), [dev/breeze/src/airflow_breeze/utils/selective_checks.py:18-170](), [.github/workflows/publish-docs-to-s3.yml:19-74](), [.github/workflows/registry-build.yml:19-41](), [.github/workflows/ci-notification.yml:19-34]()

---

## Workflow Orchestration

### CI Workflow Entry Points

Two primary GitHub Actions workflows drive the CI pipeline:

- `ci-amd.yml` — Runs on AMD64 (x86_64) runners on pull requests and pushes to release branches. It runs most of the tests and build steps for the main development flow [.github/workflows/ci-amd.yml:19-56]().
- `ci-arm.yml` — Runs on ARM64 runners mainly as scheduled canary jobs and post-merge validations on specific branches. It mirrors the `ci-amd.yml` logic but targets ARM architecture runners [.github/workflows/ci-arm.yml:19-36]().

Both workflows start with a crucial `check-run-needed` and `build-info` job that performs selective checks and emits outputs used by downstream steps to determine the subset of tests and builds to run [.github/workflows/ci-amd.yml:80-100](). For detailed workflow specifications, see [GitHub Actions Workflows](#3.1).

### CI Pipeline Architecture to Code Entities

```mermaid
graph TB
    subgraph "Execution Layer [Natural Language Space]"
        t1["Workflow Trigger"]
        t2["Selective Analysis"]
        t3["AMD64 Test Matrix"]
        t4["ARM64 Canary Run"]
        t5["Image Build & Push"]
    end

    subgraph "Code Entity Space [Codebase]"
        f1[".github/workflows/ci-amd.yml"]
        f2[".github/workflows/ci-arm.yml"]
        f3[".github/workflows/ci-image-build.yml"]
        f4["dev/breeze/src/airflow_breeze/utils/selective_checks.py"]
        f5[".github/workflows/publish-docs-to-s3.yml"]
    end

    t1 --> f1
    t1 --> f2
    t2 --> f4
    t3 --> f1
    t4 --> f2
    t5 --> f3
```

Sources: [.github/workflows/ci-amd.yml:19-110](), [.github/workflows/ci-arm.yml:19-100](), [dev/breeze/src/airflow_breeze/utils/selective_checks.py:41-100]()

---

## Selective Testing Strategy

To optimize CI resource usage and feedback time, Apache Airflow implements an advanced selective testing mechanism. The `SelectiveChecks` utility analyzes changed files against regex-defined file groups to decide whether test suites, UI checks, or documentation builds are required for a given commit or pull request [dev/breeze/src/airflow_breeze/utils/selective_checks.py:100-189]().

For detailed coverage of test type groupings, end-to-end tests, and the `SelectiveChecks` algorithms, see [Selective Testing Strategy](#3.2).

Sources: [dev/breeze/src/airflow_breeze/utils/selective_checks.py:100-189](), [dev/breeze/tests/test_selective_checks.py](), [dev/breeze/doc/ci/04_selective_checks.md]()

---

## Image Building and Caching

The CI system builds multiple Docker images needed for tests and releases, including CI images used internally by Breeze and official production images for end-users. Builds leverage GitHub Container Registry (`ghcr.io`) caching, persistent mount caches for dependency managers like `uv`, and stashed artifacts between workflow jobs [.github/workflows/ci-image-checks.yml:119-162](), [.github/workflows/registry-build.yml:158-174](), [.github/workflows/ci-image-build.yml:1-120]().

For detailed technical descriptions of the multi-stage build pipelines, cache push strategies, and caching flags, see [Image Building and Caching](#3.3).

Sources: [.github/workflows/ci-image-checks.yml:119-162](), [.github/workflows/registry-build.yml:158-174](), [.github/workflows/ci-image-build.yml:1-120]()

---

## Dependency Management and Constraints

Airflow maintains strict dependency constraints to ensure reproducibility across test environments and production deployments. Constraint files are generated automatically during CI image builds, validated via dependency upgrade workflows, and synchronized with lock files.

For detailed explanations of constraint file generation, canary runs, and `uv.lock` synchronization, see [Dependency Management and Constraints](#3.4).

Sources: [.github/workflows/generate-constraints.yml](), [scripts/in_container/run_generate_constraints.py]()

---

## Release and Registry Automation

### Documentation Publishing
The `publish-docs-to-s3.yml` workflow builds documentation packages for Airflow core and providers and uploads them to S3 buckets for live or staging publication [.github/workflows/publish-docs-to-s3.yml:19-74]().

### Provider Registry
The `registry-build.yml` workflow builds and publishes the Apache Airflow Provider Registry static website, extracting provider metadata and parameters to maintain incremental builds [.github/workflows/registry-build.yml:19-41]().

Sources: [.github/workflows/publish-docs-to-s3.yml:19-74](), [.github/workflows/registry-build.yml:19-41]()

---

## See Also

The CI/CD Pipeline topic is expanded in these detailed child pages:

- [GitHub Actions Workflows](#3.1) — Documents workflow YAML structures (`ci-amd.yml`, `ci-arm.yml`), reusable workflows, and registry pipelines.
- [Selective Testing Strategy](#3.2) — Explains `SelectiveChecks` logic for test execution filtering.
- [Image Building and Caching](#3.3) — Details image build pipelines, mount caches, and artifact stashing.
- [Dependency Management and Constraints](#3.4) — Covers constraint file generation, dependency upgrades, and lock synchronization.

### Code Entity Mapping for CI/CD Pipeline

```mermaid
graph LR
  subgraph "System Components"
    A["SelectiveChecks Engine"]
    B["CI Image Builder"]
    C["Workflow Automation"]
    D["Registry Pipeline"]
  end
  
  subgraph "Code Entities"
    A1["dev/breeze/src/airflow_breeze/utils/selective_checks.py"]
    B1[".github/workflows/ci-image-build.yml"]
    C1[".github/workflows/ci-amd.yml"]
    D1[".github/workflows/registry-build.yml"]
  end
  
  A --> A1
  B --> B1
  C --> C1
  D --> D1
```

Sources: [.github/workflows/ci-amd.yml](), [.github/workflows/ci-image-build.yml](), [.github/workflows/registry-build.yml](), [dev/breeze/src/airflow_breeze/utils/selective_checks.py]()

---

