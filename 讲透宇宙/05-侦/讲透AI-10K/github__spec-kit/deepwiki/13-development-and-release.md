<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 13 Development and Release · fetched 2026-11-19 -->

# Development and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/RELEASE-PROCESS.md](.github/workflows/RELEASE-PROCESS.md)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release-trigger.yml](.github/workflows/release-trigger.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [spec-driven.md](spec-driven.md)
- [templates/plan-template.md](templates/plan-template.md)
- [templates/spec-template.md](templates/spec-template.md)
- [templates/tasks-template.md](templates/tasks-template.md)

</details>



This page provides an overview of the development workflow and release pipeline for Spec Kit maintainers and contributors. It covers the local development process, the automated release system, and the CI/CD workflows that build and distribute the toolkit.

For detailed instructions on setting up a local development environment, see [Local Development Setup](#13.1). For the complete release process documentation, see [Release Process](#13.2). For CI/CD workflow implementation details, see [CI/CD Workflows](#13.3). For the package build system internals, see [Package Build System](#13.4).

## Scope of This Document

This document covers:
- **Local development workflow** for testing CLI, script, and template changes.
- **Release workflow architecture** featuring a split-workflow design for version consistency.
- **CI/CD pipeline overview** for linting, testing, and security scanning.
- **Development lifecycle** from code changes to published releases.

This document does NOT cover:
- Extension development (see [Developing Extensions](#7.3)).
- User-facing project initialization (see [Initializing a Project](#2.2)).
- AI Agent integration details (see [AI Agent Integration](#6)).

## Local Development Workflow

Spec Kit is a hybrid project consisting of a Python CLI (`specify_cli`) and a collection of Markdown templates and supporting scripts. Development requires validating both the Python code and the generated scaffolding.

### Environment Setup

The project uses `uv` for package management. Contributors should install Python 3.11+ and `uv` before starting [CONTRIBUTING.md:11-13]().

```bash
# Fork and clone the repository
# Configure and install dependencies with test extras
uv sync --extra test

# Verify the CLI works from source
uv run specify --help

# Install the CLI in editable mode for local testing
uv pip install -e .
```

**Sources:** [CONTRIBUTING.md:11-13](), [CONTRIBUTING.md:38-47]()

### Testing Changes

Maintainers should validate changes in a specific order to catch regressions early:

1.  **Automated Checks:** Use `pytest` to validate logic and agent configuration consistency [CONTRIBUTING.md:94-96](). 
2.  **Full Test Suite:** Run the full suite via `.venv/bin/python -m pytest tests` to ensure subpackages are resolved correctly [CONTRIBUTING.md:106-116]().
3.  **Linting:** The project uses `markdownlint-cli2` for documentation quality [.github/workflows/lint.yml:39-45]() and `shellcheck` for script validation [.github/workflows/lint.yml:55-56]().
4.  **Manual Workflow Tests:** After automated checks pass, verify slash commands like `/speckit.specify` in a target coding agent [CONTRIBUTING.md:78-82]().

### Development Workflow Diagram

This diagram maps the local development actions to the specific code entities involved.

```mermaid
graph TB
    subgraph "Local_Code_Space"
        [CLI_SRC] -- "src/specify_cli/"
        [TMPL_SRC] -- "templates/"
        [SCR_SRC] -- "scripts/"
    end

    subgraph "Validation_Commands"
        [UV_RUN] -- "uv run specify"
        [PYTEST] -- "python -m pytest tests/"
        [MD_LINT] -- "markdownlint-cli2"
        [SHELLCHECK] -- "shellcheck"
    end

    subgraph "Target_Entities"
        [VENV_BIN] -- ".venv/bin/specify"
        [AGENT_SESSION] -- "Claude/Windsurf/etc"
    end

    [CLI_SRC] --> [PYTEST]
    [CLI_SRC] --> [UV_RUN]
    
    [TMPL_SRC] --> [MD_LINT]
    [SCR_SRC] --> [SHELLCHECK]
    
    [UV_RUN] --> [VENV_BIN]
    [VENV_BIN] -- "slash command test" --> [AGENT_SESSION]
```

**Sources:** [CONTRIBUTING.md:78-116](), [.github/workflows/lint.yml:39-56]()

## Release Process Overview

Spec Kit uses an automated release process featuring a "Trigger" workflow to ensure version consistency between Git tags, `pyproject.toml`, and `CHANGELOG.md`.

### Workflow Architecture

The process relies on a split-workflow design [.github/workflows/RELEASE-PROCESS.md:7-12]():
1.  **Release Trigger (`release-trigger.yml`):** Manually started via `workflow_dispatch`. It determines the next version (manual or auto-increment) [.github/workflows/release-trigger.yml:29-64](), updates `pyproject.toml` [.github/workflows/release-trigger.yml:79-82](), and automatically generates `CHANGELOG.md` entries from git commits since the last tag [.github/workflows/release-trigger.yml:84-118]().
2.  **Release Workflow (`release.yml`):** Automatically triggered by the push of a version tag (e.g., `v*`) [.github/workflows/release.yml:3-6](). It creates the official GitHub Release and populates it with installation instructions [.github/workflows/release.yml:41-88]().

### Release Pipeline Diagram

This diagram bridges the high-level release stages with the specific GitHub Actions workflows.

```mermaid
graph LR
    subgraph "Phase_1_Trigger"
        [DISPATCH] -- "workflow_dispatch"
        [TRIG_WF] -- "release-trigger.yml"
    end

    subgraph "Phase_2_Tagging"
        [PYPROJ] -- "pyproject.toml"
        [CHANGELOG] -- "CHANGELOG.md"
        [GIT_TAG] -- "git tag vX.Y.Z"
    end

    subgraph "Phase_3_Artifacts"
        [REL_WF] -- "release.yml"
        [GH_RELEASE] -- "GitHub Release"
    end

    [DISPATCH] --> [TRIG_WF]
    [TRIG_WF] -- "update version" --> [PYPROJ]
    [TRIG_WF] -- "generate from commits" --> [CHANGELOG]
    [TRIG_WF] -- "push tag" --> [GIT_TAG]
    
    [GIT_TAG] -- "on: push: tags" --> [REL_WF]
    [REL_WF] --> [GH_RELEASE]
```

**Sources:** [.github/workflows/release-trigger.yml:1-178](), [.github/workflows/release.yml:1-88](), [.github/workflows/RELEASE-PROCESS.md:1-152]()

## CI/CD Pipeline Architecture

The repository utilizes several workflows to maintain code quality and automate documentation.

| Workflow | File Path | Purpose |
| :--- | :--- | :--- |
| **Lint** | `.github/workflows/lint.yml` | Runs `markdownlint` and `shellcheck` on all Markdown and Shell files [.github/workflows/lint.yml:11-56](). |
| **CodeQL** | `.github/workflows/codeql.yml` | Performs semantic analysis for security vulnerabilities in Python and Actions [.github/workflows/codeql.yml:10-32](). |
| **Docs Deploy** | `.github/workflows/docs.yml` | Builds and deploys the DocFX site to GitHub Pages when `docs/` changes [.github/workflows/docs.yml:26-69](). |
| **Release Trigger** | `.github/workflows/release-trigger.yml` | Manages versioning, changelog generation, and tag creation [.github/workflows/release-trigger.yml:12-171](). |

### Security Scanning
In addition to CodeQL, contributors can run local security audits using `pip-audit` to check for known vulnerabilities in dependencies [CONTRIBUTING.md:121-122]().

**Sources:** [.github/workflows/lint.yml:1-56](), [.github/workflows/codeql.yml:1-32](), [CONTRIBUTING.md:121-122]()

## Development to Release Lifecycle

The complete lifecycle for a contribution follows these steps:

1.  **Branching:** Create a branch following the `<type>/<number>-<short-slug>` convention (e.g., `feat/2342-workflow-cli`) [CONTRIBUTING.md:60-72]().
2.  **Pull Request:** Submit PR with descriptive commit messages. These messages are vital as they directly become the `CHANGELOG.md` entries [.github/workflows/RELEASE-PROCESS.md:35-49]().
3.  **Trigger Release:** A maintainer runs the "Release Trigger" workflow. This workflow creates a release branch, updates the version, pushes the tag, and opens a PR to merge the version bump back to `main` [.github/workflows/release-trigger.yml:158-171]().
4.  **Publishing:** The `release.yml` workflow reacts to the tag push, creates the GitHub release, and summarizes changes [.github/workflows/release.yml:79-88]().
5.  **Dev-Increment:** The trigger workflow automatically increments the version to a `.dev0` state (e.g., `0.1.12.dev0`) after the tag is pushed to ensure development installs are clearly marked [.github/workflows/release-trigger.yml:142-156]().

**Sources:** [CONTRIBUTING.md:60-72](), [.github/workflows/release-trigger.yml:142-171](), [.github/workflows/RELEASE-PROCESS.md:50-96]()

---

