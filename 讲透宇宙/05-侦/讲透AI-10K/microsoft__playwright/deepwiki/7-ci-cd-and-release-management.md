<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 7 CI/CD and Release Management · fetched 2026-11-19 -->

# CI/CD and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/download-artifact/action.yml](.github/actions/download-artifact/action.yml)
- [.github/actions/run-test/action.yml](.github/actions/run-test/action.yml)
- [.github/actions/upload-blob-report/action.yml](.github/actions/upload-blob-report/action.yml)
- [.github/workflows/create_test_report.yml](.github/workflows/create_test_report.yml)
- [.github/workflows/infra.yml](.github/workflows/infra.yml)
- [.github/workflows/pr-ci-triage.yml](.github/workflows/pr-ci-triage.yml)
- [.github/workflows/tests_bidi.yml](.github/workflows/tests_bidi.yml)
- [.github/workflows/tests_mcp.yml](.github/workflows/tests_mcp.yml)
- [.github/workflows/tests_primary.yml](.github/workflows/tests_primary.yml)
- [.github/workflows/tests_secondary.yml](.github/workflows/tests_secondary.yml)
- [.github/workflows/triage_linux.yml](.github/workflows/triage_linux.yml)
- [.github/workflows/triage_mac.yml](.github/workflows/triage_mac.yml)
- [.github/workflows/triage_win.yml](.github/workflows/triage_win.yml)
- [tests/android/playwright.config.ts](tests/android/playwright.config.ts)
- [tests/bidi/csvReporter.ts](tests/bidi/csvReporter.ts)
- [tests/bidi/playwright.config.ts](tests/bidi/playwright.config.ts)
- [tests/config/testMode.ts](tests/config/testMode.ts)
- [tests/config/testModeFixtures.ts](tests/config/testModeFixtures.ts)
- [tests/electron/playwright.config.ts](tests/electron/playwright.config.ts)
- [tests/installation/playwright.config.ts](tests/installation/playwright.config.ts)
- [tests/library/playwright.config.ts](tests/library/playwright.config.ts)
- [tests/mcp/playwright.config.ts](tests/mcp/playwright.config.ts)
- [tests/playwright-test/playwright.config.ts](tests/playwright-test/playwright.config.ts)
- [tests/webview/playwright.config.ts](tests/webview/playwright.config.ts)

</details>



This document provides an overview of Playwright's continuous integration (CI), testing infrastructure, and release management processes. It introduces the key GitHub Actions workflows that sustain code quality, orchestrate multi-platform browser testing, automate browser dependency rolling, and publish Playwright releases across npm, Docker registries, and language binding repositories.

For detailed descriptions of test execution, release publishing, and cross-language coordination, see the following linked child pages:
- [Test Workflows](#7.1)
- [Release and Distribution](#7.2)
- [Cross-Language Synchronization](#7.3)

---

## Overview

Playwright’s CI/CD infrastructure is implemented entirely using GitHub Actions workflows and reusable composite actions. The system spans multiple coordinated domains:

- **Automated Testing**: Runs comprehensive tests across a broad matrix of operating systems, browsers, and Node.js versions.
- **Release Management**: Publishes npm packages, Docker images, Trace Viewer deployments, and browser driver artifacts.
- **Browser Dependency Rolling**: Automates updating bundled browser revisions via dedicated workflows.
- **MCP Validation**: Executes dedicated tests for the Model Context Protocol backend.
- **Automated Maintenance**: Includes test flake fixing and issue triage workflows.

### High-Level Workflow Architecture

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        TestsPrimary["tests_primary.yml"]
        TestsSecondary["tests_secondary.yml"]
        TestsMCP["tests_mcp.yml"]
        CreateReport["create_test_report.yml"]
        Triages["triage workflows"]
    end
    
    subgraph "Reusable Composite Actions"
        RunTest["run-test (composite)"]
        UploadBlob["upload-blob-report (action)"]
        DownloadArtifact["download-artifact (action)"]
    end
    
    subgraph "Post-Processing Tools"
        MergeReports["playwright merge-reports"]
        PostComment["postReportComment (tests/config/postReportComment.ts)"]
    end

    TestsPrimary -- "uses" --> RunTest
    TestsSecondary -- "uses" --> RunTest
    TestsMCP -- "uses" --> RunTest

    RunTest -- "triggers" --> UploadBlob
    UploadBlob -- "uploads" --> Artifacts["blob-report-* GitHub Artifacts"]
    
    Artifacts -- "consumed by" --> CreateReport
    CreateReport -- "downloads via" --> DownloadArtifact
    CreateReport -- "executes" --> MergeReports
    CreateReport -- "calls" --> PostComment
    PostComment -- "updates" --> PR["GitHub Pull Request Comment"]
    
    CreateReport -- "signals" --> Triages
```

This diagram maps major workflows to code-centric entities such as the reusable `run-test` composite action ([.github/actions/run-test/action.yml](#)), the `upload-blob-report` action, blob report artifacts produced by test jobs, and the aggregate reporting workflow `create_test_report.yml` that runs merging and PR status updating ([.github/workflows/create_test_report.yml](#), [tests/config/postReportComment.js](#)).

---

## Test Execution Strategy

Playwright’s test workflows target a comprehensive coverage matrix across operating systems, browser engines, and Node.js versions ensuring stability and quality for diverse user environments. The tests exercise both the core API and extended features including tracing, driver mode, Android support, and web component tests.

**Primary Characteristics:**

- **Primary Test Workflow (`tests_primary.yml`)**:  
  Executes on Linux Ubuntu 22.04 (including ARM variants) with Chromium, Firefox, and WebKit browsers. Tests run on Node.js versions 20, 22, 24, and 26. Includes VSCode extension test suite and sharded test runs for parallelism. Utilizes the reusable `run-test` composite action to install browsers and execute commands like `npm run test` and `npm run ttest` ([.github/workflows/tests_primary.yml:33-183]()).

- **Secondary Test Workflow (`tests_secondary.yml`)**:  
  Runs on macOS (Intel and ARM) and Windows for Chromium, Firefox, and WebKit. Covers scenarios such as tracing features (`PWTEST_TRACE=1`), driver mode tests, Android tests, and package installation testing on various Node.js versions. Also employs the `run-test` action ([.github/workflows/tests_secondary.yml:22-131]()).

- **Test Sharding and Report Uploads**:  
  Tests are sharded using the `--shard` parameter, with shard weights balancing test execution time across shards. Each shard produces a "blob" report serialized format containing detailed test results and artifacts. The reusable `run-test` composite action uploads these reports as GitHub artifacts for downstream aggregation ([.github/actions/run-test/action.yml:1-84]()).

- **Blob Reports**:  
  Blob reports enable decoupled parallel test execution and later unified result merging for consistent reporting and failure detection ([.github/workflows/create_test_report.yml](#)).

### Test Matrix and Commands Illustration

```mermaid
graph TB
    subgraph OperatingSystems
        Ubuntu["Ubuntu 22.04 / 24.04"]
        MacOS["macOS 14 / 15 (Intel & ARM)"]
        Windows["Windows Latest"]
    end
    
    subgraph Browsers
        Chromium["chromium"]
        Firefox["firefox"]
        WebKit["webkit"]
    end

    subgraph NodeVersions
        Node20["Node 20"]
        Node22["Node 22"]
        Node24["Node 24"]
        Node26["Node 26"]
    end

    subgraph TestCommands
        TestCmd["npm run test"]
        ShardedTests["npm run ttest -- --shard=x/y"]
        CompiledTests["npm run ctest"]
        MCPTests["npm run test-mcp"]
    end

    Ubuntu --> Chromium & Firefox & WebKit
    MacOS --> Chromium & Firefox & WebKit
    Windows --> Chromium & Firefox & WebKit

    Chromium --> Node20 & Node22 & Node24 & Node26
    Firefox --> Node20
    WebKit --> Node20

    MacOS --> TestCmd & ShardedTests
    Ubuntu --> TestCmd
    Windows --> CompiledTests
```

For a deep dive into test run configuration, shard balancing, the reusable test action, and blob report aggregation, see [Test Workflows](#7.1).

---

## Release and Distribution

Playwright's release automation handles publishing artifacts across several channels and distribution formats.

- **NPM Package Publishing**: Automated workflows build and publish Playwright packages to npm under various tags (`@next`, `@beta`, `@latest`). These workflows execute version management, changelog updates, and package publishing.

- **Docker Image Creation and Publishing**: Official Docker images for supported Linux distros and languages are built and published to Microsoft Artifact Registry. Several Dockerfiles manage specific environments and browser dependencies ([docs/src/docker.md](#)).

- **Browser Revision Rolling**: The `roll_browser_into_playwright.yml` workflow automatically updates the bundled browser revisions in the repository by creating PRs when new upstream versions are available ([.github/workflows/roll_browser_into_playwright.yml](#)).

- **Trace Viewer Deployment**: The Trace Viewer web app is deployed to a dedicated subdomain with continuous delivery pipelines managed via actions.

- **Playwright Driver and Internal Packages**: Specialized workflows build, test, and publish the Playwright Driver and other foundational components.

Details on workflow configurations, Dockerfiles, rolling updates automation, and publishing mechanics are documented in [Release and Distribution](#7.2).

---

## Blob Report Aggregation

Playwright tests produce detailed "blob" reports for each shard and environment. These reports are uploaded as GitHub Artifacts after each test job.

The `create_test_report.yml` workflow triggers upon completion of test workflows (`tests 1`, `tests 2`, MCP, etc.). It downloads all blob report artifacts using a dedicated download action, merges them using the `playwright merge-reports` CLI, and generates a unified HTML report viewable in the browser. This workflow also posts status updates and comments on the pull request if test failures are detected and triage is allowed.

This mechanism ensures comprehensive test results aggregation despite extensive parallelization.

```mermaid
sequenceDiagram
    participant TestJobs as RunTest jobs
    participant Upload as upload-blob-report
    participant GitHub as GitHub Actions Artifacts
    participant CreateReportWF as create_test_report.yml
    participant MergeCmd as npx playwright merge-reports
    participant PostComment as postReportComment
    participant PR as GitHub Pull Request

    TestJobs->>Upload: upload blob-report-*
    Upload->>GitHub: publish artifacts
    GitHub->>CreateReportWF: trigger on workflow_run completion
    CreateReportWF->>GitHub: download all artifacts
    CreateReportWF->>MergeCmd: merge reports
    CreateReportWF->>PostComment: post report comment
    PostComment->>PR: update PR with test results
```

Sources: [.github/workflows/create_test_report.yml:1-121](), [.github/actions/upload-blob-report/action.yml:1-28](), [.github/actions/run-test/action.yml:30-84]()

---

## Cross-Language Synchronization

Playwright maintains consistent API surfaces across JavaScript, Python, Java, and .NET language bindings.

- The `pr_check_client_side_changes` workflow detects changes to client-side TypeScript API files or documentation.
- Upon detection, it automatically creates tracking issues or updates them in the Python, Java, and .NET binding repositories to ensure language ports remain in sync.
- Maintains multi-language documentation and release notes consistency.

For an in-depth explanation of this workflow and associated documentation practices, refer to [Cross-Language Synchronization](#7.3).

---

## Summary

Playwright’s CI/CD encompasses:

- Extensive, parallelized cross-browser, cross-platform testing with detailed shard management and artifact reporting.
- Automated, multi-channel release management including npm packages, Docker images, and browser revision updates.
- Structured aggregation of distributed test results into unified reports and PR feedback.
- Cross-language API change detection and synchronization workflows to maintain coherent SDKs and docs.

---

## Navigation to Related Topics

For detailed technical descriptions on these subjects, please visit:

- [Test Workflows](#7.1)  
  Deep dive into primary and secondary test workflows, reusable testing actions, configuration files per suite, sharding strategy, flakiness dashboard, and blob report aggregation.

- [Release and Distribution](#7.2)  
  Documentation of publishing workflows for npm, Docker, trace viewer deployment, the driver, and browser revision rolling automation with Dockerfile details.

- [Cross-Language Synchronization](#7.3)  
  Details on API change detection workflows, issue creation in language binding repos, and management of multi-language documentation and release notes.

---

Sources:  
[.github/workflows/tests_primary.yml:33-183](),  
[.github/workflows/tests_secondary.yml:22-131](),  
[.github/actions/run-test/action.yml:1-84](),  
[.github/workflows/create_test_report.yml:1-121](),  
[tests/config/postReportComment.js:1-120](),  
[.github/workflows/tests_mcp.yml:1-55](),  
[.github/workflows/infra.yml:1-58]()

---

