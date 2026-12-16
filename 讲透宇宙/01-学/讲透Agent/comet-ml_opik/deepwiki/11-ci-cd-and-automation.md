<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 11 CI/CD and Automation · fetched 2026-11-13 -->

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/commands/comet/create-and-run-tests.md](.agents/commands/comet/create-and-run-tests.md)
- [.github/actions/npm-token-preflight/action.yml](.github/actions/npm-token-preflight/action.yml)
- [.github/actions/typescript-sdk-build-and-publish/action.yml](.github/actions/typescript-sdk-build-and-publish/action.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/build_and_publish_sdk.yaml](.github/workflows/build_and_publish_sdk.yaml)
- [.github/workflows/build_and_push_docker.yaml](.github/workflows/build_and_push_docker.yaml)
- [.github/workflows/build_apps.yml](.github/workflows/build_apps.yml)
- [.github/workflows/docker-vulnerability-scan.yaml](.github/workflows/docker-vulnerability-scan.yaml)
- [.github/workflows/external_pr_policy.yml](.github/workflows/external_pr_policy.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/migration_prefix_check.yml](.github/workflows/migration_prefix_check.yml)
- [.github/workflows/opik-optimizer-publish.yml](.github/workflows/opik-optimizer-publish.yml)
- [.github/workflows/opik_wizard_publish.yml](.github/workflows/opik_wizard_publish.yml)
- [.github/workflows/pr-auto-assign.yml](.github/workflows/pr-auto-assign.yml)
- [.github/workflows/pr-lint.yml](.github/workflows/pr-lint.yml)
- [.github/workflows/publish_cursor_extension.yml](.github/workflows/publish_cursor_extension.yml)
- [.github/workflows/release-wrapper-release-n-deploy.yml](.github/workflows/release-wrapper-release-n-deploy.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/trigger_test_env_on_label.yaml](.github/workflows/trigger_test_env_on_label.yaml)
- [.github/workflows/typescript_sdk_integration_publish.yml](.github/workflows/typescript_sdk_integration_publish.yml)
- [.github/workflows/typescript_sdk_publish.yml](.github/workflows/typescript_sdk_publish.yml)
- [.github/workflows/update_helm_readme.yaml](.github/workflows/update_helm_readme.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/opik-documentation/documentation/fern/docs-v2/contributing/overview.mdx](apps/opik-documentation/documentation/fern/docs-v2/contributing/overview.mdx)
- [apps/opik-frontend/.gitignore](apps/opik-frontend/.gitignore)
- [scripts/analyze_trivy_report.sh](scripts/analyze_trivy_report.sh)
- [scripts/check_backend_migration_conflicts.sh](scripts/check_backend_migration_conflicts.sh)
- [scripts/precommit-detect-hooks.py](scripts/precommit-detect-hooks.py)
- [scripts/precommit-fe-lint.sh](scripts/precommit-fe-lint.sh)
- [scripts/precommit-hook-descriptions.tsv](scripts/precommit-hook-descriptions.tsv)
- [scripts/test_precommit_wrappers.sh](scripts/test_precommit_wrappers.sh)

</details>



## Purpose and scope

This page gives a high-level map of Opik’s GitHub Actions automation: how workflows coordinate application builds, releases, SDK publishing, deployment previews, and repository maintenance. It also summarizes contribution checks and points to child pages for workflow-specific details. [CONTRIBUTING.md:60-76]()

Sources: [CONTRIBUTING.md:60-76]()

---

## Workflow landscape

The workflows in `.github/workflows/` cover both reusable build steps and end-to-end automation. For example, `build_apps.yml` derives or accepts a version and calls the reusable `build_and_push_docker.yaml`; `release.yaml` coordinates the tagged release and invokes application, SDK, and Helm publishing workflows. [`.github/workflows/build_apps.yml:39-78`]() [`.github/workflows/build_apps.yml:82-150`]() [`.github/workflows/release.yaml:40-68`]() [`.github/workflows/release.yaml:69-76`]() [`.github/workflows/release.yaml:110-176`]()

**Diagram: Release orchestration from version to published artifacts**

```mermaid
flowchart LR
    Release["release.yaml"]
    Version["version.txt"]
    Tag["create-git-tag"]
    Apps["build_apps.yml"]
    Docker["build_and_push_docker.yaml"]
    Python["build_and_publish_sdk.yaml"]
    TS["typescript_sdk_publish.yml"]
    Integrations["typescript_sdk_integration_publish.yml"]
    Helm["publish_helm_chart.yaml"]

    Version --> Release
    Release --> Tag
    Tag --> Apps
    Apps --> Docker
    Tag --> Python
    Tag --> TS
    Tag --> Integrations
    Tag --> Helm
```

Sources: [`.github/workflows/release.yaml:40-68`]() [`.github/workflows/release.yaml:69-76`]() [`.github/workflows/release.yaml:110-176`]() [`.github/workflows/build_apps.yml:82-150`]()

---

## Versioning and releases

The release workflow reads the release version from `version.txt`, performs a PyPI Trusted Publishing preflight, and creates or reuses a Git tag before starting artifact publishing. The release then calls the application image workflow, Python SDK workflow, TypeScript SDK workflows, and Helm chart workflow. [`.github/workflows/release.yaml:40-68`]() [`.github/workflows/release.yaml:69-108`]() [`.github/workflows/release.yaml:110-176`]()

For non-release application builds, `build_apps.yml` can derive a version from the base version, branch name, and workflow run number. The reusable Docker workflow uses the supplied version for image metadata and enables the `latest` tag for release builds. [`.github/workflows/build_apps.yml:94-134`]() [`.github/workflows/build_and_push_docker.yaml:172-180`]()

For details, see [SDK Release Pipeline](#11.3) and [Helm Chart Publishing](#11.2).

Sources: [`.github/workflows/release.yaml:40-68`]() [`.github/workflows/release.yaml:69-108`]() [`.github/workflows/release.yaml:110-176`]() [`.github/workflows/build_apps.yml:94-134`]() [`.github/workflows/build_and_push_docker.yaml:172-180`]()

---

## Application image builds and test environments

`build_apps.yml` is the application-image orchestrator. It calls `build_and_push_docker.yaml` for service images; that reusable workflow generates a build matrix across image types and target platforms, then builds and pushes images to `ghcr.io/comet-ml/opik`. [`.github/workflows/build_apps.yml:136-183`]() [`.github/workflows/build_and_push_docker.yaml:54-103`]() [`.github/workflows/build_and_push_docker.yaml:162-189`]()

The `trigger_test_env_on_label.yaml` workflow responds to the `test-environment` pull-request label or a manual dispatch. It builds adhoc images from the pull-request branch and triggers deployment dispatches for a base version and the newly built version. [`.github/workflows/trigger_test_env_on_label.yaml:4-12`]() [`.github/workflows/trigger_test_env_on_label.yaml:88-106`]() [`.github/workflows/trigger_test_env_on_label.yaml:108-139`]() [`.github/workflows/trigger_test_env_on_label.yaml:157-172`]()

**Diagram: Application build workflow entities**

```mermaid
flowchart LR
    BuildApps["build_apps.yml"]
    SetVersion["set-version job"]
    Backend["opik-backend"]
    PythonBackend["opik-python-backend"]
    Sandbox["opik-sandbox-executor-python"]
    DockerWorkflow["build_and_push_docker.yaml"]
    Matrix["generate-matrix job"]
    GHCR["ghcr.io/comet-ml/opik"]
    LabelWorkflow["trigger_test_env_on_label.yaml"]
    Dispatch["deploy-opik-test-env repository dispatch"]

    BuildApps --> SetVersion
    SetVersion --> Backend
    SetVersion --> PythonBackend
    SetVersion --> Sandbox
    Backend --> DockerWorkflow
    PythonBackend --> DockerWorkflow
    Sandbox --> DockerWorkflow
    DockerWorkflow --> Matrix
    Matrix --> GHCR
    LabelWorkflow --> BuildApps
    LabelWorkflow --> Dispatch
```

Sources: [`.github/workflows/build_apps.yml:82-83`]() [`.github/workflows/build_apps.yml:136-183`]() [`.github/workflows/build_and_push_docker.yaml:54-103`]() [`.github/workflows/build_and_push_docker.yaml:162-189`]() [`.github/workflows/trigger_test_env_on_label.yaml:88-106`]() [`.github/workflows/trigger_test_env_on_label.yaml:118-139`]()

For details, see [Application Docker Build Pipeline](#11.4).

Sources: [`.github/workflows/build_apps.yml:82-183`]() [`.github/workflows/build_and_push_docker.yaml:54-189`]() [`.github/workflows/trigger_test_env_on_label.yaml:4-12`]() [`.github/workflows/trigger_test_env_on_label.yaml:88-172`]()

---

## Data sync, code generation, and SDK publishing

Automation includes recurring data synchronization and SDK generation workflows, alongside separate release workflows for Python and TypeScript packages. The release workflow invokes the Python SDK workflow and the TypeScript core and integration publishing workflows; those workflows distinguish build-and-test runs from release publishing. [`.github/workflows/release.yaml:123-167`]() [`.github/workflows/build_and_publish_sdk.yaml:96-147`]() [`.github/workflows/typescript_sdk_publish.yml:4-21`]() [`.github/workflows/typescript_sdk_integration_publish.yml:4-18`]()

For details on pricing synchronization, provider-model synchronization, and OpenAPI/Fern generation, see [Data Sync and Codegen Workflows](#11.1). For package versioning and release triggers, see [SDK Release Pipeline](#11.3).

Sources: [`.github/workflows/release.yaml:123-167`]() [`.github/workflows/build_and_publish_sdk.yaml:96-147`]() [`.github/workflows/typescript_sdk_publish.yml:4-21`]() [`.github/workflows/typescript_sdk_integration_publish.yml:4-18`]()

---

## Contribution checks and workflow security

Contribution guidance asks authors to run relevant formatters, linters, and tests before opening a pull request. The repository’s unified pre-commit configuration scopes hooks by path, and the documented workflow checks include `actionlint` for workflow correctness and `zizmor` for workflow security findings. Run `make hooks` to enable the local workflow hooks. [`CONTRIBUTING.md:42-48`]() [`CONTRIBUTING.md:60-69`]() [`.pre-commit-config.yaml:1-8`]()

The `pr-lint.yml` workflow checks pull-request titles, descriptions, and required sections when a pull request is opened, edited, or updated with commits. [`.github/workflows/pr-lint.yml:6-14`]() [`.github/workflows/pr-lint.yml:27-65`]()

Sources: [`CONTRIBUTING.md:42-48`]() [`CONTRIBUTING.md:60-69`]() [`.pre-commit-config.yaml:1-8`]() [`.github/workflows/pr-lint.yml:6-14`]() [`.github/workflows/pr-lint.yml:27-65`]()

---

## Child pages

- For pricing and provider data synchronization, plus OpenAPI/Fern code generation, see [Data Sync and Codegen Workflows](#11.1).
- For chart packaging, versioning, linting, and repository publishing, see [Helm Chart Publishing](#11.2).
- For SDK version management and package publishing, see [SDK Release Pipeline](#11.3).
- For Docker image builds, image versioning, and pull-request test environments, see [Application Docker Build Pipeline](#11.4).
- For backend, SDK, integration, quality, and pre-commit automation, see [Test Automation Workflows](#11.5).

Sources: [`.github/workflows/release.yaml:110-176`]() [`.github/workflows/build_apps.yml:136-183`]() [`CONTRIBUTING.md:60-76`]()

---

