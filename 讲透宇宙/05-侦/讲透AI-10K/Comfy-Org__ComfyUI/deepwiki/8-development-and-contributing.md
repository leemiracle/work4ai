<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 8 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/api-node.md](.github/PULL_REQUEST_TEMPLATE/api-node.md)
- [.github/workflows/api-node-template.yml](.github/workflows/api-node-template.yml)
- [.github/workflows/pullrequest-ci-run.yml](.github/workflows/pullrequest-ci-run.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [.github/workflows/update-version.yml](.github/workflows/update-version.yml)
- [CODEOWNERS](CODEOWNERS)
- [comfyui_version.py](comfyui_version.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page is a high-level entry point for contributors working on ComfyUI’s code, build and release processes, and tests. The project metadata defines ComfyUI as a Python project requiring Python 3.10 or later; detailed setup and subsystem guidance belongs in the child pages linked below. [pyproject.toml:1-6]()

**Sources:** [pyproject.toml:1-6]()

## Development Overview

Contributor work spans code changes, project checks, and CI validation. The repository configures Ruff and Pylint in `pyproject.toml`; GitHub Actions workflows describe GPU-enabled workflow tests for stable and nightly PyTorch builds and a labeled pull-request test workflow. [pyproject.toml:13-75](), [.github/workflows/test-ci.yml:1-49](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

**Development flow: from contribution to validation**

```mermaid
flowchart LR
    contribution["Contributor change"] --> python_project["ComfyUI Python project"]
    python_project --> ruff_config["pyproject.toml Ruff configuration"]
    python_project --> pylint_config["pyproject.toml Pylint configuration"]
    contribution --> pr_workflow["pullrequest-ci-run.yml"]
    pr_workflow --> workflow_tests["Test Workflows"]
    workflow_tests --> validation["CI results"]
```

Sources: [pyproject.toml:1-6](), [pyproject.toml:13-75](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

### Code Quality and Project Checks

Ruff is configured with selected naming, security-related, error, warning, and Pyflakes rules, alongside explicit exclusions. Pylint is also configured, with a list of disabled messages. These settings document the project’s configured static-analysis rules; they do not, by themselves, establish that every contribution is automatically checked by CI. [pyproject.toml:13-75]()

**Sources:** [pyproject.toml:13-75]()

### Contribution Paths

The supplied contribution-specific guidance concerns changes under `comfy_api_nodes/`: a GitHub Actions workflow appends the API-node pull request template when matching files change. That template asks contributors to identify the change scope and address pricing, QA, and communications checklist items. [`.github/workflows/api-node-template.yml:1-7` ](), [`.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21` ]()

**API-node contribution path: from change location to review checklist**

```mermaid
flowchart LR
    api_node_change["comfy_api_nodes/ change"] --> path_filter["api-node-template.yml path filter"]
    path_filter --> template_workflow["Append API Node PR template"]
    template_workflow --> api_node_checklist["api-node.md checklist"]
    api_node_checklist --> scope["Scope"]
    api_node_checklist --> pricing["Pricing and billing"]
    api_node_checklist --> qa["QA"]
    api_node_checklist --> comms["Communications"]
```

Sources: [.github/workflows/api-node-template.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21]()

## Build and Release System

The project version is declared in `pyproject.toml`, and `comfyui_version.py` identifies itself as generated from that version. A GitHub Actions workflow handles version-file updates for qualifying pull requests that change `pyproject.toml`; it does not document the full release or packaging process. [pyproject.toml:1-6](), [comfyui_version.py:1-3](), [.github/workflows/update-version.yml:1-59]()

For details on versioning, frontend compilation, packaging, and release workflows, see [Build and Release System](#8.2).

**Sources:** [pyproject.toml:1-6](), [comfyui_version.py:1-3](), [.github/workflows/update-version.yml:1-59]()

## Testing

The supplied CI configuration runs a `Test Workflows` step through `comfy-org/comfy-action`. The main workflow defines stable and nightly configurations, while the pull-request workflow runs when the `Run-CI-Test` label is applied and defines an operating-system and Python-version matrix. These workflow files describe CI coverage, not the full local test suite. [.github/workflows/test-ci.yml:1-49](), [.github/workflows/test-ci.yml:74-99](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

For test infrastructure and test types, see [Testing](#8.3).

**Sources:** [.github/workflows/test-ci.yml:1-49](), [.github/workflows/test-ci.yml:74-99](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

## Project Structure

This overview does not prescribe a directory layout. The available contribution-specific reference is the API-node path filter and PR checklist described above; broader details on core modules, application components, migrations, and middleware are covered on the child page. [.github/workflows/api-node-template.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21]()

For directory layout and module responsibilities, see [Project Structure](#8.1).

**Sources:** [.github/workflows/api-node-template.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21]()

## Child Pages

- [Project Structure](#8.1) — Directory layout and major codebase components.
- [Build and Release System](#8.2) — Versioning, compilation, packaging, and release workflows.
- [Testing](#8.3) — Test infrastructure and CI validation.

**Sources:** [pyproject.toml:1-6](), [.github/workflows/update-version.yml:1-59](), [.github/workflows/test-ci.yml:1-49]()

---

