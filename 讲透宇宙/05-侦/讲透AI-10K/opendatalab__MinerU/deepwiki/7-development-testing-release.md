<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 7 Development, Testing & Release · fetched 2026-11-19 -->

# Development, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/bug_report_zh.yml](.github/ISSUE_TEMPLATE/bug_report_zh.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/mkdocs.yml](.github/workflows/mkdocs.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [docs/en/usage/sdk_api.md](docs/en/usage/sdk_api.md)
- [docs/next/README.md](docs/next/README.md)
- [docs/next/code-map.md](docs/next/code-map.md)
- [docs/next/decisions/0003-parse-request-wait-batches.md](docs/next/decisions/0003-parse-request-wait-batches.md)
- [docs/next/decisions/0004-doclib-http-api-resources.md](docs/next/decisions/0004-doclib-http-api-resources.md)
- [docs/next/decisions/0013-doc-content-progressive-reading.md](docs/next/decisions/0013-doc-content-progressive-reading.md)
- [docs/next/invariants.md](docs/next/invariants.md)
- [docs/next/pitfalls.md](docs/next/pitfalls.md)
- [docs/zh/usage/sdk_api.md](docs/zh/usage/sdk_api.md)
- [scripts/ci/changes.py](scripts/ci/changes.py)
- [scripts/sync_issue_template_version.py](scripts/sync_issue_template_version.py)
- [tests/ci/test_checks.py](tests/ci/test_checks.py)
- [tests/ci/test_issue_template_release_sync.py](tests/ci/test_issue_template_release_sync.py)

</details>



This page provides an overview of contributor-facing infrastructure in MinerU 4.x, covering the test suites, continuous integration and validation scripts, CI/CD pipelines, release automation, and the documentation site.

As a PARENT page, this section introduces the overarching development infrastructure. For comprehensive technical details, see the respective child pages:
- [Test Suite & Benchmarks](#7.1) — Layout of `tests/unittest`, conftest fixtures, benchmark scripts, and validation utilities.
- [CI/CD & Release Pipeline](#7.2) — GitHub Actions workflows, tag-based versioning, issue-template version synchronization, and PyPI publishing.
- [Documentation System & Design Notes](#7.3) — MkDocs site structure, `docs/next` specifications, ADRs, and design documents.

---

## Testing Strategy & Coverage Infrastructure

MinerU employs a multi-layered testing framework ranging from unit tests under `tests/unittest` to CLI integration checks, linting, and change-based classification [.github/workflows/cli.yml:1-112](). The CI execution environment uses `uv` for dependency installation and enforces checks via `pytest` and `ruff` [.github/workflows/cli.yml:42-71](). Change detection scripts optimize CI workloads by classifying modified paths through `scripts/ci/changes.py` [.github/workflows/cli.yml:22-40](), [scripts/ci/changes.py:13-32]().

Test execution bridges natural language workflows to concrete code entities and execution entrypoints via GitHub Actions configurations.

### Diagram: Change Detection and Test Execution Pipeline
```mermaid
graph TD
    A["GitHubWorkflowEvent"] -->|"invokesChanges"| B["scripts/ci/changes.py::classify_paths"]
    B -->|"outputsCodeFlag"| C[".github/workflows/cli.yml::changes"]
    C -->|"triggersLint"| D[".github/workflows/cli.yml::lint"]
    C -->|"triggersCliTest"| E[".github/workflows/cli.yml::cli-test"]
    E -->|"runsPytest"| F["tests/unittest/"]
    E -->|"runsContractTests"| G["tests/unittest/test_parser_api_contract.py"]
```
Sources: [.github/workflows/cli.yml:22-71](), [scripts/ci/changes.py:13-32]()

For a detailed breakdown of test categories, benchmark utilities, and conftest fixtures, see [Test Suite & Benchmarks](#7.1).

Sources: [.github/workflows/cli.yml:22-71](), [scripts/ci/changes.py:13-32]()

---

## CI/CD Workflows, Version Synchronization & Release Pipeline

The project utilizes GitHub Actions workflows (`cli.yml`, `python-package.yml`, and `mkdocs.yml`) to automate testing, build validation, documentation deployment, and package publication [.github/workflows/cli.yml:1-10](), [.github/workflows/python-package.yml:1-15](). Following a release, the automation synchronizes recent stable release versions into bug report templates via `scripts/sync_issue_template_version.py` [.github/workflows/python-package.yml:165-214](), [scripts/sync_issue_template_version.py:6-40](). This script reads published wheel metadata and GitHub release history to update the `software_version` dropdown in `bug_report.yml` and `bug_report_zh.yml` [.github/ISSUE_TEMPLATE/bug_report.yml:77-86](), [.github/ISSUE_TEMPLATE/bug_report_zh.yml:76-85](), [scripts/sync_issue_template_version.py:42-62](), [scripts/sync_issue_template_version.py:65-94]().

This validation pipeline connects release tagging directly to metadata verification and issue template version syncing across configurations.

### Diagram: Release Synchronization and Packaging Pipeline
```mermaid
graph TD
    A["TagPushEvent"] -->|"triggersRelease"| B[".github/workflows/python-package.yml::publish"]
    B -->|"publishesToPyPI"| C["PyPI"]
    B -->|"triggersSyncJob"| D[".github/workflows/python-package.yml::sync-issue-template"]
    D -->|"invokesSyncScript"| E["scripts/sync_issue_template_version.py::main"]
    E -->|"readsWheelVersion"| F["scripts/sync_issue_template_version.py::read_wheel_version"]
    E -->|"readsReleaseHistory"| G["scripts/sync_issue_template_version.py::read_release_versions"]
    E -->|"updatesTemplates"| H[".github/ISSUE_TEMPLATE/bug_report.yml"]
    E -->|"updatesZhTemplate"| I[".github/ISSUE_TEMPLATE/bug_report_zh.yml"]
```
Sources: [.github/workflows/python-package.yml:130-214](), [scripts/sync_issue_template_version.py:6-40](), [scripts/sync_issue_template_version.py:42-62](), [scripts/sync_issue_template_version.py:65-94](), [.github/ISSUE_TEMPLATE/bug_report.yml:77-86](), [.github/ISSUE_TEMPLATE/bug_report_zh.yml:76-85]()

For details on the full release pipeline, cross-version installation matrices, and PyPI publishing, see [CI/CD & Release Pipeline](#7.2).

Sources: [.github/workflows/python-package.yml:130-214](), [scripts/sync_issue_template_version.py:6-40]()

---

## Documentation System & Design Specifications

Documentation is powered by MkDocs (configured in `mkdocs.yml`) and maintained across English and Chinese directories (`docs/en` and `docs/zh`) [docs/next/README.md:1-19](). Architectural invariants, future plans, code maps, and design decisions (ADRs) are systematically organized under `docs/next/` [docs/next/README.md:1-19](), [docs/next/code-map.md:1-26](), [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37]().

Development rules and module boundaries are explicitly codified to guide contributors and programmatic agents, preventing common integration traps and ensuring adherence to core system invariants [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37](). For instance, `docs/next/pitfalls.md` outlines common implementation boundaries such as differing default tiers for various entry points, the separation of product tiers from model backends, and strict adherence to schema 2.0 for `ParseResult` and HTTP/ZIP outputs [docs/next/pitfalls.md:5-22]().

### Diagram: Documentation and Specification Architecture
```mermaid
graph TD
    A["DocumentationRoot"] -->|"configuredBy"| B["mkdocs.yml"]
    B -->|"checkedBy"| C[".github/workflows/mkdocs.yml::docs-build-check"]
    A -->|"containsSpecs"| D["docs/next/README.md"]
    D -->|"mapsModules"| E["docs/next/code-map.md"]
    D -->|"enforcesInvariants"| F["docs/next/invariants.md"]
    D -->|"documentsPitfalls"| G["docs/next/pitfalls.md"]
```
Sources: [.github/workflows/mkdocs.yml:1-60](), [docs/next/README.md:1-19](), [docs/next/code-map.md:1-26](), [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37]()

For details on site architecture, `docs/next` specifications, and ADR workflows, see [Documentation System & Design Notes](#7.3).

Sources: [.github/workflows/mkdocs.yml:1-60](), [docs/next/README.md:1-19](), [docs/next/code-map.md:1-26](), [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37]()

---

