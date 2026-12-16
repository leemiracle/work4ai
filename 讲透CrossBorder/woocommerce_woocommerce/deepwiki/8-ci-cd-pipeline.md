<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 8 CI/CD Pipeline · fetched 2026-11-17 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-woocommerce-monorepo/action.yml](.github/actions/setup-woocommerce-monorepo/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-assignment.yml](.github/workflows/release-assignment.yml)
- [.github/workflows/release-build-zip-file.yml](.github/workflows/release-build-zip-file.yml)
- [.github/workflows/release-bump-version.yml](.github/workflows/release-bump-version.yml)
- [.github/workflows/release-cfe-prr-issue-validation.yml](.github/workflows/release-cfe-prr-issue-validation.yml)
- [.github/workflows/release-code-freeze.yml](.github/workflows/release-code-freeze.yml)
- [.github/workflows/release-commits-and-contributors.yml](.github/workflows/release-commits-and-contributors.yml)
- [.github/workflows/release-compile-changelog.yml](.github/workflows/release-compile-changelog.yml)
- [.github/workflows/release-feature-highlights-notification.yml](.github/workflows/release-feature-highlights-notification.yml)
- [.github/workflows/release-new-release-published.yml](.github/workflows/release-new-release-published.yml)
- [.github/workflows/release-open-issue-warning.yml](.github/workflows/release-open-issue-warning.yml)
- [.github/workflows/release-release-events-proxy.yml](.github/workflows/release-release-events-proxy.yml)
- [.github/workflows/release-trends-analysis.yml](.github/workflows/release-trends-analysis.yml)
- [.github/workflows/release-update-stable-tag.yml](.github/workflows/release-update-stable-tag.yml)
- [.github/workflows/release-upload-to-wporg.yml](.github/workflows/release-upload-to-wporg.yml)
- [.github/workflows/scripts/release-check-db-updates.js](.github/workflows/scripts/release-check-db-updates.js)
- [tools/monorepo-utils/.eslintrc.js](tools/monorepo-utils/.eslintrc.js)
- [tools/monorepo-utils/dist/index.js](tools/monorepo-utils/dist/index.js)
- [tools/monorepo-utils/src/ci-jobs/README.md](tools/monorepo-utils/src/ci-jobs/README.md)
- [tools/monorepo-utils/src/ci-jobs/index.ts](tools/monorepo-utils/src/ci-jobs/index.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/config.spec.ts](tools/monorepo-utils/src/ci-jobs/lib/__tests__/config.spec.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/file-changes.spec.ts](tools/monorepo-utils/src/ci-jobs/lib/__tests__/file-changes.spec.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/job-processing.spec.ts](tools/monorepo-utils/src/ci-jobs/lib/__tests__/job-processing.spec.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/package-file.spec.ts](tools/monorepo-utils/src/ci-jobs/lib/__tests__/package-file.spec.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/project-graph.spec.ts](tools/monorepo-utils/src/ci-jobs/lib/__tests__/project-graph.spec.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/test-environment.spec.ts](tools/monorepo-utils/src/ci-jobs/lib/__tests__/test-environment.spec.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/test-package.json](tools/monorepo-utils/src/ci-jobs/lib/__tests__/test-package.json)
- [tools/monorepo-utils/src/ci-jobs/lib/__tests__/test-pnpm-list.json](tools/monorepo-utils/src/ci-jobs/lib/__tests__/test-pnpm-list.json)
- [tools/monorepo-utils/src/ci-jobs/lib/config.ts](tools/monorepo-utils/src/ci-jobs/lib/config.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/file-changes.ts](tools/monorepo-utils/src/ci-jobs/lib/file-changes.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/job-processing.ts](tools/monorepo-utils/src/ci-jobs/lib/job-processing.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/project-graph.ts](tools/monorepo-utils/src/ci-jobs/lib/project-graph.ts)
- [tools/monorepo-utils/src/ci-jobs/lib/test-environment.ts](tools/monorepo-utils/src/ci-jobs/lib/test-environment.ts)
- [tools/monorepo-utils/src/code-freeze/commands/changelog/index.ts](tools/monorepo-utils/src/code-freeze/commands/changelog/index.ts)
- [tools/monorepo-utils/src/code-freeze/commands/changelog/lib/index.ts](tools/monorepo-utils/src/code-freeze/commands/changelog/lib/index.ts)
- [tools/monorepo-utils/src/code-freeze/commands/changelog/types.ts](tools/monorepo-utils/src/code-freeze/commands/changelog/types.ts)
- [tools/monorepo-utils/src/code-freeze/commands/index.ts](tools/monorepo-utils/src/code-freeze/commands/index.ts)

</details>





## Purpose and Scope

This document provides a high-level overview of the WooCommerce monorepo's continuous integration and continuous deployment (CI/CD) system. The system uses GitHub Actions workflows to automate code validation, testing, building, and releasing processes. These workflows are designed to optimize the monorepo environment, ensuring efficient and selective job execution based on code changes.

For detailed technical coverage of each area, please refer to the corresponding child pages:

- [GitHub Actions Workflows](#8.1)  
- [CI Job Generation and Orchestration](#8.2)  
- [Test Execution and Sharding](#8.3)  
- [Build and Release Process](#8.4)  
- [PR Automation and Tooling](#8.5)  

For local testing setup and environment details, see [Test Environment and Tooling (#7.5)]().

---

## Overview

The WooCommerce CI/CD pipeline is implemented using GitHub Actions workflows that trigger on pull requests, branch pushes, and scheduled events. These workflows handle:

- Automated linting and code validation
- Comprehensive test execution (unit, integration, E2E, performance)
- Selective job matrix generation based on code changes
- Artifact management and merged test reporting
- Release build creation, version bumping, changelog generation, and WordPress.org deployment
- Post-merge automation and pull request tooling

This design provides scalability and efficiency by running only the necessary validation for affected projects, enabling parallel execution, and integrating notifications for failures.

---

## CI/CD Workflow Components and Flow

```mermaid
graph TB
    PR["pull_request<br/>Event"]
    PUSH["push<br/>Event<br/>(trunk/release/*)"]
    WORKFLOW_CALL["workflow_call<br/>Event"]
    SCHEDULE["Scheduled<br/>Event"]
    
    PR --> CHANGE_DETECT["Change Detection<br/>identify-jobs-to-run"]
    PUSH --> PROJECT_JOBS["Direct Job Matrix Generation<br/>project-jobs"]
    WORKFLOW_CALL --> PROJECT_JOBS
    SCHEDULE --> NIGHTLY["Nightly Build<br/>workflow"]
    
    CHANGE_DETECT --> FILTERED["Filtered Job Execution<br/>(lint, test, validation)"]
    PROJECT_JOBS --> FULL["Full Job Execution"]
    
    NIGHTLY --> BUILD["Nightly Build and Upload"]
    
    subgraph "Main CI Flow"
        CHANGE_DETECT
        PROJECT_JOBS
        FILTERED
        FULL
    end
    
    subgraph "Release Automation"
        BUILD_RELEASE["Build/Release Processes"]
        PR_AUTOMATION["PR Automation and Tooling"]
    end
    
    FULL --> BUILD_RELEASE
    BUILD_RELEASE --> PR_AUTOMATION
```

**Diagram: High-level CI/CD Pipeline Trigger and Workflow Flow**

**Sources:** [.github/workflows/ci.yml:1-144](), [.github/workflows/nightly-builds.yml:1-65]()

---

## Change Detection and Job Filtering on Pull Requests

To optimize test and lint execution on pull requests, the pipeline implements a change detection step named `identify-jobs-to-run` using the `dorny/paths-filter` GitHub Action. This step categorizes changed files into validation needs:

- `needs-code-validation`: Triggered if changes are outside markdown, docs manifests, changelog files, GitHub workflow files, etc.
- `needs-changelog-validation`: Triggered when packages or plugins source code (excluding changelog/readme) changes
- `needs-markdown-validation`: Triggered if markdown files outside `.github` are changed
- `needs-syncpack-validation`: Triggered if workspace dependency files `.syncpackrc` or `pnpm-lock.yaml` change

Each downstream job conditionally executes based on these flags, reducing unnecessary runs.

```mermaid
graph LR
    Files["Changed files in PR"]
    
    subgraph Path Filtering Rules
        CodeValidation["Needs code validation?"]
        ChangelogValidation["Needs changelog validation?"]
        MarkdownValidation["Needs markdown validation?"]
        SyncpackValidation["Needs syncpack validation?"]
    end
    
    Files --> CodeValidation
    Files --> ChangelogValidation
    Files --> MarkdownValidation
    Files --> SyncpackValidation
    
    CodeValidation --> CodeFlag["{{needs-code-validation}}"]
    ChangelogValidation --> ChangelogFlag["{{needs-changelog-validation}}"]
    MarkdownValidation --> MarkdownFlag["{{needs-markdown-validation}}"]
    SyncpackValidation --> SyncpackFlag["{{needs-syncpack-validation}}"]

    CodeFlag --> DownstreamJobs
    ChangelogFlag --> DownstreamJobs
    MarkdownFlag --> DownstreamJobs
    SyncpackFlag --> DownstreamJobs
    
    style CodeFlag fill:#eee,stroke:#ccc
    style ChangelogFlag fill:#eee,stroke:#ccc
    style MarkdownFlag fill:#eee,stroke:#ccc
    style SyncpackFlag fill:#eee,stroke:#ccc
```

**Diagram: Change category detection for selective job execution**

**Sources:** [.github/workflows/ci.yml:44-65](), [.github/workflows/ci.yml:122-150]()

---

## Dynamic Job Matrix Generation ('project-jobs')

The critical component orchestrating the execution of CI tasks is the `project-jobs` job. It dynamically generates job matrices that indicate which projects require linting, testing, or reporting based on detected changes.

Flow summary:

- For pull requests, passes PR number to `pnpm utils ci-jobs` to analyze changed files and dependencies
- For pushes, generates a full job matrix without filtering
- The job outputs JSON arrays describing:
  - `lint-jobs`: projects to lint, with commands and flags
  - `test-jobs`: projects to test, including environment variables, test types, and command details
  - `report-jobs`: test report names for artifact merging

Downstream workflows then consume these matrices to spawn parallel jobs efficiently.

```mermaid
graph TB
    project-jobs["project-jobs Job"]
    GH_SCRIPT["actions/github-script<br/>(runs pnpm utils ci-jobs)"]
    MONOREPO_UTILS["monorepo-utils ci-jobs"]
    ANALYSIS["Changed files analysis and project identification"]
    MATRIX_GEN["Generate lint/test/report job matrices"]
    
    project-jobs --> GH_SCRIPT
    GH_SCRIPT --> MONOREPO_UTILS
    MONOREPO_UTILS --> ANALYSIS
    ANALYSIS --> MATRIX_GEN
    
    MATRIX_GEN --> LINT_JOBS["lint-jobs output"]
    MATRIX_GEN --> TEST_JOBS["test-jobs output"]
    MATRIX_GEN --> REPORT_JOBS["report-jobs output"]
    
    LINT_JOBS --> LINT_MATRIX["project-lint-jobs matrix"]
    TEST_JOBS --> TEST_MATRIX["project-test-jobs matrix"]
    REPORT_JOBS --> REPORT_MATRIX["test-reports matrix"]
```

**Diagram: Job matrix dynamic generation flow**

**Sources:** [.github/workflows/ci.yml:67-122]()

---

## Validation and Linting Jobs

The CI workflow runs various validation jobs based on the filtered outputs and matrices:

- **Lint Jobs:** Run with a concurrency of up to 4 jobs; use the `setup-woocommerce-monorepo` action for selective installs and builds, and target only PR events with code validation [.github/workflows/ci.yml:123-150]()
- **Syncpack Validation:** Ensures dependency version consistency across workspace projects using the `syncpack` tool and `.syncpackrc` configuration; fails if mismatches found and advises remediation [.github/workflows/ci.yml:460-487]()
- **Changelog Validation:** Validates changelog entries exist for PRs modifying releases packages; runs only on relevant PRs with author and branch filters and uses custom scripts plus `pnpm changelog validate` [.github/workflows/ci.yml:488-530]()
- **Markdown Validation:** Runs `markdownlint-cli` on markdown files altered outside GitHub workflows and validates Docusaurus docs build on `docs/**` folder files [.github/workflows/ci.yml:531-571]()

These jobs help maintain code quality and documentation standards systematically.

**Sources:** [.github/workflows/ci.yml:123-150](), [.github/workflows/ci.yml:460-571]()

---

## Test Execution and Sharding Strategy

Tests are executed in parallel across multiple matrix dimensions: project, test type (unit, E2E, performance), and environment.

Each test job follows this pipeline:

1. Checkout code at target ref
2. Run `setup-woocommerce-monorepo` for selective dependency install/build based on test type
3. Optionally start Docker `wp-env` environment for WordPress-dependent tests
4. For release artifacts, replace source code with downloaded ZIP
5. Retrieve last-run artifacts if re-running failed tests (E2E)
6. Execute test commands with optional sharding arguments
7. Upload test results and last-run data artifacts

Test commands and environments are customized per matrix entry to align with test requirements.

```mermaid
graph TB
    TEST_MATRIX["Test Matrix Entry"]

    subgraph Job Execution
        CHECKOUT["Checkout Code"]
        SETUP["setup-woocommerce-monorepo Action"]
        ENV_START["Start wp-env Docker if needed"]
        LAST_RUN["Download .last-run.json for rerun"]
        RUN_TESTS["Run tests: pnpm run <command>"]
        UPLOAD_ARTIFACTS["Upload test results artifacts"]
    end
    
    TEST_MATRIX --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> ENV_START
    ENV_START --> LAST_RUN
    LAST_RUN --> RUN_TESTS
    RUN_TESTS --> UPLOAD_ARTIFACTS
```

**Diagram: Test job execution pipeline**

Timeouts vary by event and test type (e.g., 20 min for PR E2E tests, 15 min for PHP unit tests; 6 hours for other runs) to balance CI resource use and responsiveness. Tests also report metrics to BuildKite for performance tracking.

**Sources:** [.github/workflows/ci.yml:150-290]()

---

## Job Evaluation, Reporting, and Alerts

Once all validation and test jobs complete, an `evaluate-project-jobs` job aggregates their results to produce a single comprehensive status check:

- Checks `project-jobs` success (job matrix generation)
- Uses GitHub API via `evaluate-jobs-conclusions.js` to fetch status of all related jobs
- Outputs a JSON array listing non-successful jobs for further action

If failures exist on non-PR events, the `alert-on-failure` job sends Slack notifications to designated channels for quick triage.

```mermaid
graph TB
    upstream["Upstream Jobs"]
    eval["evaluate-project-jobs"]
    slack["alert-on-failure"]

    upstream --> eval
    eval --> slack
```

Channels used include:

- `DEFAULT_CHECKS_CHANNEL` for trunk/branch CI failures
- `RELEASE_CHECKS_CHANNEL` for release validation runs
- `DAILY_CHECKS_CHANNEL` for scheduled nightly checks

**Sources:** [.github/workflows/ci.yml:290-374]()

---

## Artifact Management and Test Reporting

Test jobs upload their results artifacts with shard-specific suffixes (e.g., `e2e-pw__0`, `e2e-pw__1`, etc.) to distinguish parallel shards.

These are merged in the `test-reports` job using `actions/upload-artifact/merge`, which:

- Aggregates shard artifacts per report name
- Removes individual shard artifacts post-merge
- Names merged artifacts uniquely using the run attempt

On successful merge, a dispatch triggers a separate GitHub workflow in the `woocommerce/woocommerce-test-reports` repository to generate Allure test reports and publish them via GitHub Pages.

```mermaid
graph TB
    shard1["Test Job Shard 1"]
    shard2["Test Job Shard 2"]
    shardN["Test Job Shard N"]

    shard1 --> upload1["Upload artifact e2e-pw__0"]
    shard2 --> upload2["Upload artifact e2e-pw__1"]
    shardN --> uploadN["Upload artifact e2e-pw__N"]

    upload1 --> merge["test-reports merges shards"]
    upload2 --> merge
    uploadN --> merge

    merge --> dispatch["Dispatch report workflow"]

    dispatch --> allure["Generate Allure Report"]
    allure --> publish["Publish GitHub Pages"]
    publish --> dashboard["Public Dashboard at woocommerce.github.io/woocommerce-test-reports"]
```

A summary link to the test report dashboard is added to the GitHub Actions UI, facilitating easy access:

- For PRs: links to PR-specific filtered reports
- For trunk commits: links to commit-specific reports

Note: Reports take a few minutes to become available.

**Sources:** [.github/workflows/ci.yml:206-215](), [.github/workflows/ci.yml:273-460]()

---

## Nightly Build Pipeline

Nightly builds are generated via a scheduled workflow running daily at midnight UTC (.github/workflows/nightly-builds.yml).

Key steps include:

- Fetching the latest commit SHA from `trunk`
- Updating a stable `nightly` git tag to point to this SHA
- Checking out the repository at the `nightly` tag
- Running the monorepo setup and build script to produce `woocommerce-trunk-nightly.zip`
- Uploading the ZIP asset to a designated GitHub release, replacing previous nightly builds

This approach provides a stable, incrementally updated nightly artifact for early testing or preview.

```mermaid
graph TB
    schedule["Scheduled Trigger (daily midnight)"]
    fetchSHA["Get trunk branch HEAD SHA"]
    updateTag["Update/Move 'nightly' git tag"]
    checkout["Checkout repository at 'nightly' tag"]
    setup["Setup monorepo environment"]
    build["Build ZIP file via build-zip.sh"]
    upload["Upload ZIP asset to GitHub release"]

    schedule --> fetchSHA --> updateTag --> checkout --> setup --> build --> upload
```

**Sources:** [.github/workflows/nightly-builds.yml:1-65]()

---

## Additional Supporting Components

### Setup Composite Action

The reusable composite GitHub Action `.github/actions/setup-woocommerce-monorepo` encapsulates environment setup steps:

- Installs Node.js, PHP (configurable versions), PNPM
- Caches PNPM store, Node cache, Composer dependencies, Playwright downloads conditionally
- Parses project filters for install/build commands
- Executes installs and builds with support for optimized partial builds (e.g., backend-only build for PHP unit tests)

This centralized setup eases maintenance and standardization across all CI jobs.

### Allure Report Installation

A script `.github/workflows/scripts/install-allure.sh` handles installation of the Allure testing framework (version 2.27.0), crucial for visualizing test results in the reporting workflows.

This script:

- Checks and installs a compatible Java version required by Allure
- Downloads and installs Allure into a user-defined directory
- Adds Allure to the system PATH for usage in test reporting

---

## Summary

The WooCommerce monorepo CI/CD pipeline is a sophisticated, multi-layered system centered on GitHub Actions:

- Dynamically detects code changes for efficient validation and testing
- Uses generated job matrices for parallel and targeted execution
- Supports sharding and artifact merging for large test suites
- Integrates Allure report generation and publishing externally
- Includes nightly build automation for early artifact availability
- Automates release processes and post-merge maintenance via separate workflows

This infrastructure ensures robust quality assurance, speedy feedback cycles, and streamlined release operations suitable for large open-source projects with diverse codebases.

---

**Sources:**

- `.github/workflows/ci.yml:1-572`  
- `.github/workflows/nightly-builds.yml:1-65`  
- `.github/workflows/release-code-freeze.yml:1-185`  
- `.github/workflows/release-compile-changelog.yml:1-192`  
- `.github/workflows/release-build-zip-file.yml:1-180`  
- `.github/workflows/release-upload-to-wporg.yml:1-220`  
- `.github/actions/setup-woocommerce-monorepo/action.yml:1-117`  
- `.github/workflows/scripts/install-allure.sh:1-30`  
- `tools/monorepo-utils/src/ci-jobs/index.ts`  
- `tools/monorepo-utils/src/ci-jobs/lib/job-processing.ts`  
- `tools/monorepo-utils/src/ci-jobs/lib/file-changes.ts`

---

