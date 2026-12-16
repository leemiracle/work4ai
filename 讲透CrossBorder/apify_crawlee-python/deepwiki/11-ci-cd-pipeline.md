<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 11 CI/CD Pipeline · fetched 2026-11-17 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_checks.yaml](.github/workflows/_checks.yaml)
- [.github/workflows/manual_release_beta.yaml](.github/workflows/manual_release_beta.yaml)
- [.github/workflows/manual_release_docs.yaml](.github/workflows/manual_release_docs.yaml)
- [.github/workflows/manual_release_stable.yaml](.github/workflows/manual_release_stable.yaml)
- [.github/workflows/manual_version_docs.yaml](.github/workflows/manual_version_docs.yaml)
- [.github/workflows/on_issue.yaml](.github/workflows/on_issue.yaml)
- [.github/workflows/on_master.yaml](.github/workflows/on_master.yaml)
- [.github/workflows/on_pull_request.yaml](.github/workflows/on_pull_request.yaml)
- [.github/workflows/on_schedule_tests.yaml](.github/workflows/on_schedule_tests.yaml)
- [.github/workflows/update_playwright_version.yaml](.github/workflows/update_playwright_version.yaml)

</details>



**Purpose**: This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for Crawlee Python. It covers the GitHub Actions workflows that automate code quality checks, testing, releases, documentation deployment, and template validation. For information about local development and testing, see [Local Setup and Dependencies](#9.1) and [Testing Infrastructure](#9.3). For details on the release automation process itself, see [Release Automation](#11.2). For code quality enforcement details, see [Code Quality Checks](#11.3).

**Scope**: This page focuses on the workflow orchestration, pipeline architecture, and integration points between different automation jobs. It does not cover the implementation details of individual checks (linting, type checking) or the content of documentation generation.

## CI/CD Architecture Overview

The Crawlee Python CI/CD system is built on GitHub Actions and consists of several primary workflows that handle different automation concerns. The workflows are designed to be composable, with shared logic extracted into reusable workflows from the `apify/workflows` repository.

### Overall Pipeline Flow

```mermaid
graph TD
    Dev["Developer<br/>Local Changes"]
    PR_Open["Pull Request<br/>Opened"]
    PR_Update["Pull Request<br/>Updated"]
    Push_Master["Push to master"]
    Manual_Dispatch["Manual Trigger<br/>(workflow_dispatch)"]
    Scheduled_Cron["Scheduled Cron"]

    subgraph "Core Workflows"
        on_pull_request[".github/workflows/on_pull_request.yaml"]
        on_master[".github/workflows/on_master.yaml"]
        on_issue[".github/workflows/on_issue.yaml"]
        on_schedule_tests[".github/workflows/on_schedule_tests.yaml"]
        update_playwright_version[".github/workflows/update_playwright_version.yaml"]
    end

    subgraph "Reusable Workflows (called by others)"
        _checks[".github/workflows/_checks.yaml"]
        manual_release_beta[".github/workflows/manual_release_beta.yaml"]
        manual_release_stable[".github/workflows/manual_release_stable.yaml"]
        manual_release_docs[".github/workflows/manual_release_docs.yaml"]
        manual_version_docs[".github/workflows/manual_version_docs.yaml"]
    end

    Dev --> PR_Open
    Dev --> Push_Master
    PR_Open --> on_issue
    PR_Open --> on_pull_request
    PR_Update --> on_pull_request

    on_pull_request --> _checks
    on_master --> _checks
    Manual_Dispatch --> _checks

    _checks --> ActionsLint["Actions lint check"]
    _checks --> SpellCheck["Spell check"]
    _checks --> LintCheck["Lint check"]
    _checks --> TypeCheck["Type check"]
    _checks --> MarkdownLint["Markdown lint check"]
    _checks --> WebsiteLint["Website lint check"]
    _checks --> ImageLint["Image lint check"]
    _checks --> UnitTests["Unit tests"]
    _checks --> PackageCheck["Package check"]
    _checks --> DocCheck["Doc check"]

    Push_Master -- "If commit starts with 'docs'" --> manual_release_docs
    Push_Master -- "If commit starts with 'feat', 'fix', 'perf', 'refactor', 'style'" --> manual_release_beta

    Manual_Dispatch -- "Trigger Beta Release" --> manual_release_beta
    Manual_Dispatch -- "Trigger Stable Release" --> manual_release_stable
    Manual_Dispatch -- "Trigger Docs Release" --> manual_release_docs
    Manual_Dispatch -- "Trigger Docs Versioning" --> manual_version_docs

    manual_release_beta --> PyPIPublishBeta["PyPI Publish (Beta)"]
    manual_release_beta --> manual_release_docs["Doc Release Post Publish"]

    manual_release_stable --> PyPIPublishStable["PyPI Publish (Stable)"]
    manual_release_stable --> GitHubRelease["GitHub Release"]
    manual_release_stable --> manual_version_docs["Version Docs"]
    manual_release_stable --> manual_release_docs["Doc Release"]

    manual_release_docs --> GitHubPages["GitHub Pages Deployment"]
    manual_release_docs --> CloudFrontInvalidation["CloudFront Cache Invalidation"]

    Scheduled_Cron --> on_schedule_tests
    Manual_Dispatch -- "Trigger Scheduled Tests" --> on_schedule_tests
    on_schedule_tests --> E2ETests["End-to-end tests"]
    on_schedule_tests --> NotifyOnFailure["Notify Slack on failure"]

    Scheduled_Cron --> update_playwright_version
    Manual_Dispatch -- "Trigger Playwright Update" --> update_playwright_version
    update_playwright_version --> CreatePR["Create/Update PR"]

    on_issue --> LabelIssues["Add labels"]
```

**Sources**: [.github/workflows/_checks.yaml:1-188](), [.github/workflows/on_schedule_tests.yaml:1-193](), [.github/workflows/manual_release_docs.yaml:1-104](), [.github/workflows/manual_version_docs.yaml:1-131](), [.github/workflows/manual_release_stable.yaml:1-164](), [.github/workflows/on_master.yaml:1-68](), [.github/workflows/manual_release_beta.yaml:1-109](), [.github/workflows/update_playwright_version.yaml:1-97](), [.github/workflows/on_pull_request.yaml:1-21](), [.github/workflows/on_issue.yaml:1-34]()

## Workflow Trigger Matrix

The following table summarizes when each workflow executes and what triggers it:

| Workflow | Pull Request | Push to Master | Manual Dispatch | Scheduled | Called by Others |
|:------------------------------------|:------------:|:--------------:|:---------------:|:---------:|:----------------:|
| `_checks.yaml` | ✓ | ✓ | ✓ | - | ✓ |
| `on_pull_request.yaml` | ✓ | - | - | - | - |
| `on_master.yaml` | - | ✓ | ✓ | - | - |
| `on_issue.yaml` | ✓ (target) | - | - | - | - |
| `on_schedule_tests.yaml` | ✓ | - | ✓ | ✓ | - |
| `update_playwright_version.yaml` | - | - | ✓ | ✓ | - |
| `manual_release_beta.yaml` | - | ✓ | ✓ | - | - |
| `manual_release_stable.yaml` | - | - | ✓ | - | - |
| `manual_release_docs.yaml` | - | - | ✓ | - | ✓ |
| `manual_version_docs.yaml` | - | - | ✓ | - | ✓ |

**Sources**: [.github/workflows/_checks.yaml:3-7](), [.github/workflows/on_pull_request.yaml:3-6](), [.github/workflows/on_master.yaml:3-19](), [.github/workflows/on_issue.yaml:3-11](), [.github/workflows/on_schedule_tests.yaml:3-24](), [.github/workflows/update_playwright_version.yaml:3-10](), [.github/workflows/manual_release_beta.yaml:3-10](), [.github/workflows/manual_release_stable.yaml:3-23](), [.github/workflows/manual_release_docs.yaml:3-21](), [.github/workflows/manual_version_docs.yaml:3-21]()

## Workflow Architecture

The CI/CD pipeline is structured around a core reusable workflow, `_checks.yaml`, which encapsulates all code quality and testing jobs. Other workflows then orchestrate calls to this reusable workflow or other specialized workflows based on their triggers and purpose. For details, see [Workflow Architecture](#11.1).

## Release Automation

The project employs a robust release automation system that supports both beta and stable releases, integrates with conventional commits, and handles PyPI publishing and GitHub release creation. For details, see [Release Automation](#11.2).

## Code Quality Checks

A comprehensive suite of code quality checks is enforced in the CI pipeline, including linting, type checking, spell checking, and various static analysis tools. These checks run on every pull request and push to `master`. For details, see [Code Quality Checks](#11.3).

---

