<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 8 CI/CD and Quality Assurance · fetched 2026-11-13 -->

# CI/CD and Quality Assurance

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

This page gives a high-level map of Langflow’s continuous integration, testing, quality checks, and release automation. It links to child pages for implementation details rather than documenting individual jobs and test suites here. The workflows include pull-request and manually triggered CI, scheduled nightly builds, and a manually dispatched release workflow [.github/workflows/ci.yml:1-59]() [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/release.yml:1-69]().

For details, see [Testing Strategy](#8.1), [CI Pipeline](#8.2), [Release Process](#8.3), [Nightly Builds](#8.4), [Code Quality Tools](#8.5), [Docker Build System](#8.6), [Cross-Platform Testing](#8.7), and [Accessibility Testing and Remediation](#8.8).

Sources: [.github/workflows/ci.yml:1-59]() [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/release.yml:1-69]()

## CI/CD architecture overview

Langflow’s GitHub Actions workflows coordinate validation and artifact delivery. The CI workflow runs for pull requests and merge groups and can also be called or dispatched; the nightly workflow runs on a schedule or by manual dispatch; and the release workflow is manually dispatched. Reusable test workflows include Python and frontend test workflows [.github/workflows/ci.yml:1-59]() [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/release.yml:1-69]() [.github/workflows/python_test.yml:1-40]() [.github/workflows/typescript_test.yml:1-59]().

**Diagram: CI/CD triggers mapped to workflow files**

```mermaid
graph LR
    subgraph "Natural Language Space"
        PR["Pull request"]
        MergeGroup["Merge group"]
        Schedule["Scheduled nightly run"]
        ManualCI["Manual CI run"]
        ManualNightly["Manual nightly run"]
        ManualRelease["Manual release run"]
    end

    subgraph "Code Entity Space"
        CI[".github/workflows/ci.yml"]
        Nightly[".github/workflows/nightly_build.yml"]
        Release[".github/workflows/release.yml"]
        PythonTests[".github/workflows/python_test.yml"]
        FrontendTests[".github/workflows/typescript_test.yml"]
    end

    PR --> CI
    MergeGroup --> CI
    ManualCI --> CI
    Schedule --> Nightly
    ManualNightly --> Nightly
    ManualRelease --> Release
    CI --> PythonTests
    CI --> FrontendTests
```

Sources: [.github/workflows/ci.yml:1-59]() [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/release.yml:1-69]() [.github/workflows/python_test.yml:1-40]() [.github/workflows/typescript_test.yml:1-59]()

## 8.1 Testing Strategy

For details, see [Testing Strategy](#8.1).

Testing spans backend Python tests, frontend tests, and Playwright end-to-end suites. The backend Makefile target runs `pytest` with duration data and least-duration splitting; the Python workflow also defines a separate job for tests that require the optional bundles extra [Makefile:149-177]() [.github/workflows/python_test.yml:69-129]().

The frontend test workflow selects suites and shards based on inputs and detected changes. Playwright’s configuration defines its test directory, CI retries and worker count, and the services used by its test environment [.github/workflows/typescript_test.yml:106-188]() [src/frontend/playwright.config.ts:17-60]() [src/frontend/playwright.config.ts:122-174]().

**Diagram: Test concepts mapped to execution entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        BackendUnit["Backend unit tests"]
        BundleGuarded["Bundle-guarded tests"]
        FrontendSuite["Frontend test suites"]
        BrowserE2E["Browser end-to-end tests"]
    end

    subgraph "Code Entity Space"
        MakeTarget["Makefile:unit_tests"]
        PyJob["python_test.yml:build"]
        BundleJob["python_test.yml:bundle-guarded-tests"]
        SuiteJob["typescript_test.yml:determine-test-suite"]
        PlaywrightConfig["src/frontend/playwright.config.ts"]
    end

    BackendUnit --> MakeTarget
    BackendUnit --> PyJob
    BundleGuarded --> BundleJob
    FrontendSuite --> SuiteJob
    BrowserE2E --> PlaywrightConfig
```

Sources: [Makefile:149-177]() [.github/workflows/python_test.yml:58-129]() [.github/workflows/typescript_test.yml:106-188]() [src/frontend/playwright.config.ts:17-60]()

## 8.2 CI Pipeline

For details, see [CI Pipeline](#8.2).

The CI workflow uses path filters to help determine which test suites are relevant to changes. The frontend test workflow invokes `dorny/paths-filter` with `.github/changes-filter.yaml`; that file defines paths for areas such as Python, frontend, components, API, database, and storage [.github/workflows/ci.yml:1-59]() [.github/workflows/typescript_test.yml:121-155]() [.github/changes-filter.yaml:1-31]() [.github/changes-filter.yaml:45-123]().

The workflow also supports a `run-all-tests` input, while the frontend workflow can accept explicit suite selections. For the job-level orchestration and `ci-scripts` tests, see the child page [.github/workflows/ci.yml:20-34]() [.github/workflows/typescript_test.yml:17-59]().

Sources: [.github/workflows/ci.yml:20-59]() [.github/workflows/typescript_test.yml:17-59]() [.github/workflows/typescript_test.yml:121-155]() [.github/changes-filter.yaml:1-31]() [.github/changes-filter.yaml:45-123]()

## 8.3 Release Process

For details, see [Release Process](#8.3).

The release workflow is manually dispatched and takes a release tag and source commit along with options for package releases, bundle releases, Docker builds, prereleases, and dry runs. Its early validation checks that the supplied commit is a full SHA matching the checked-out source and validates release-tag conditions [.github/workflows/release.yml:1-69]() [.github/workflows/release.yml:97-149]().

The workflow’s inputs distinguish `langflow-base`, `langflow`, LFX, SDK, bundles, and Docker build stages. The detailed ordering, inventory gates, publication steps, and regression handling are covered on the child page [.github/workflows/release.yml:15-69]().

Sources: [.github/workflows/release.yml:1-69]() [.github/workflows/release.yml:97-149]()

## 8.4 Nightly Builds

For details, see [Nightly Builds](#8.4).

The nightly workflow is scheduled daily and can also be started manually. It resolves a release branch, generates shared tags for Langflow and Langflow Base, and generates separate tags for LFX and the SDK before preparing the tagged source [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/nightly_build.yml:52-73]() [.github/workflows/nightly_build.yml:111-175]().

The downstream nightly release workflow accepts package tags and build options for LFX, Langflow Base, Langflow, and Docker images. See the child page for the complete build and hash-history process [.github/workflows/release_nightly.yml:1-44]().

Sources: [.github/workflows/nightly_build.yml:1-37]() [.github/workflows/nightly_build.yml:52-73]() [.github/workflows/nightly_build.yml:111-175]() [.github/workflows/release_nightly.yml:1-44]()

## 8.5 Code Quality Tools

For details, see [Code Quality Tools](#8.5).

Python autofix automation runs Ruff checks and formatting on qualifying pull requests, then submits the resulting changes through the autofix action. The project initialization target also installs pre-commit hooks [.github/workflows/py_autofix.yml:1-36]() [Makefile:85-89]().

Other linting, formatting, secrets checks, and frontend quality workflows are covered on the child page [.github/workflows/lint-py.yml]() [.github/workflows/style-check-py.yml]() [.github/workflows/lint-js.yml]().

Sources: [.github/workflows/py_autofix.yml:1-36]() [Makefile:85-89]() [.github/workflows/lint-py.yml]() [.github/workflows/style-check-py.yml]() [.github/workflows/lint-js.yml]()

## 8.6 Docker Build System

For details, see [Docker Build System](#8.6).

Docker builds are part of the release and nightly automation. The release workflow exposes separate Docker build inputs for Langflow Base and Langflow, and the nightly release workflow accepts corresponding image-build options [.github/workflows/release.yml:40-48]() [.github/workflows/release_nightly.yml:7-19]().

Image variants, build architecture, and security defaults are described on the child page [.github/workflows/docker-build-v2.yml]() [.github/workflows/docker-nightly-build.yml]().

Sources: [.github/workflows/release.yml:40-48]() [.github/workflows/release_nightly.yml:7-19]() [.github/workflows/docker-build-v2.yml]() [.github/workflows/docker-nightly-build.yml]()

## 8.7 Cross-Platform Testing

For details, see [Cross-Platform Testing](#8.7).

The cross-platform workflow tests package installation across operating systems, architectures, and Python versions. Its shown matrix includes Linux AMD64, macOS Intel and Apple Silicon, and Windows AMD64 configurations [.github/workflows/cross-platform-test.yml:143-186]().

A separate database migration validation workflow exercises an upgrade from a stable installation to a nightly version using PostgreSQL. The child page documents the broader platform matrix and migration checks [.github/workflows/db-migration-validation.yml:1-50]() [.github/workflows/db-migration-validation.yml:63-177]().

Sources: [.github/workflows/cross-platform-test.yml:143-186]() [.github/workflows/db-migration-validation.yml:1-50]() [.github/workflows/db-migration-validation.yml:63-177]()

## 8.8 Accessibility Testing and Remediation

For details, see [Accessibility Testing and Remediation](#8.8).

Accessibility testing and remediation are covered in the dedicated child page. The available workflow excerpt establishes that frontend tests are orchestrated through a reusable workflow, but does not provide enough detail to describe the accessibility program’s individual scanners, specifications, or remediation tools here [.github/workflows/typescript_test.yml:1-59]().

Sources: [.github/workflows/typescript_test.yml:1-59]()

---

