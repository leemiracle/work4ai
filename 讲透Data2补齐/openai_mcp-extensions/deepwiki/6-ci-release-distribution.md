<!-- source: DeepWiki mcp.deepwiki.com · repo openai/mcp-extensions · page 6 CI, Release & Distribution · fetched 2026-11-22 -->

# CI, Release & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [release-please-config.json](release-please-config.json)

</details>



This section provides a high-level overview of the automation infrastructure supporting continuous integration, release management, package validation, and distribution for the OpenAI MCP Extensions repository. It describes how the system orchestrates quality checks using GitHub Actions workflows (`.github/workflows/ci.yml` and `.github/workflows/checks.yml`), automates releases with `release-please` (`release-please-config.json`), validates package artifacts via scripts like `check_packages.py`, and manages marketplace packaging and publishing (`.github/workflows/checks.yml`). Detailed technical insights and usage instructions for each automation sub-topic are delegated to child pages.

---

## Continuous Integration (CI) Workflows

The repository employs GitHub Actions workflows to enforce code quality, run tests, and validate builds with every push and pull request against the `main` branch. The primary CI orchestration happens via `.github/workflows/ci.yml`, which invokes the modularized `.github/workflows/checks.yml` workflow containing a comprehensive set of linting, type checking, testing, and packaging validation jobs.

Key automation steps include:
- Setting up Node.js and Python environments to support building and testing both TypeScript and Python SDKs (`.github/workflows/checks.yml:62-74`).
- Rehearsing release-please configurations using `.github/scripts/rehearse_releases.mjs` (`.github/workflows/checks.yml:79-84`).
- Running linting tools (`ruff`), type checkers (`pyright` for Python, TypeScript built-in checks), and test suites (`.github/workflows/checks.yml:91-110`).
- Building and validating release artifacts (Python wheels, source distributions, and npm tarballs) via `.github/workflows/checks.yml:112-126`.
- Uploading validated package artifacts and packaging the Agent Marketplace into a zipped archive via `python .github/scripts/package_marketplace.py` (`.github/workflows/checks.yml:127-146`).

For a detailed breakdown of the workflows, triggers, gating jobs, and specific steps, see [CI Workflows](#6.1).

Title: CI Checks Pipeline Workflow
```mermaid
flowchart LR
  subgraph Code_Entities ["Code Entity Space"]
    A["ci.yml"] -->|triggers| B["checks.yml"]
    B -->|runs dry-run| C["rehearse_releases.mjs"]
    B -->|inspects artifacts| D["check_packages.py"]
    B -->|creates zip| E["package_marketplace.py"]
  end
  subgraph Execution_Roles ["Natural Language Space"]
    B -->|lint & type check| F["ruff & pyright & pnpm check"]
    B -->|unit tests| G["pytest & pnpm test"]
    D -->|wheel/sdist checks| H["Artifact Integrity"]
    E -->|marketplace output| I["marketplace.zip"]
  end
```
Sources:  
`.github/workflows/ci.yml:1-68`  
`.github/workflows/checks.yml:1-146`  

---

## Release Automation via release-please

Release management is automated using the `release-please` GitHub Action along with the configuration manifest `release-please-config.json`. This system automates version bumping, release PR generation on changes merged to `main`, and the tagging of releases for Python (`python`) and Node (`typescript`) packages (`release-please-config.json:1-20`).

Post release-please execution, separate validation jobs confirm that tagged artifacts match expectations, verifying tag ancestry and package integrity. Upon successful validations, publishing jobs deploy packages to PyPI and npm using OpenID Connect (OIDC) for secure tokens.

For the complete release workflow and instructions, see [Release Automation (release-please)](#6.2).

Title: Release and Distribution Flow
```mermaid
flowchart TD
  subgraph Release_Components ["Code Entity Space"]
    A["release-please-config.json"] -->|configures behavior| B["release.yml"]
    B -->|invokes validation| C["checks.yml"]
    C -->|feeds metadata| D["release-please"]
  end
  subgraph Distribution_Targets ["Natural Language Space"]
    D -->|publishes python package| E["PyPI via OIDC"]
    D -->|publishes node package| F["npm via OIDC"]
    C -->|publishes marketplace bundle| G["GitHub Release marketplace-latest"]
  end
```
Sources:  
`release-please-config.json:1-20`  
`.github/workflows/checks.yml:79-84`  

---

## Package Validation Scripts

To maintain consistency and security of release artifacts, the repository includes Python scripts (such as `check_packages.py` and `package_smoke.py`) executed as part of the validation steps in the CI and release workflows (`.github/workflows/checks.yml:99,121`). These scripts perform version synchronization checks, tag ancestry verification against `origin/main`, and detailed inspection of built Python wheels, source distributions, and npm tarballs.

Unit tests accompany these validation scripts to guarantee their reliability.

For source code and usage of these validation scripts, see [Package Validation Scripts](#6.3).

Sources:  
`.github/workflows/checks.yml:99-121`  

---

## Agent Marketplace Packaging and Publishing

The Agent Marketplace packages and describes available MCP Extensions plugins. It uses a JSON manifest (`.agents/plugins/marketplace.json`) listing marketplace metadata and plugins, combined with a Python packaging script (`package_marketplace.py`) that builds a marketplace ZIP archive containing all relevant assets (`.github/workflows/checks.yml:135-136`).

As part of the checks workflow, the marketplace is packaged and uploaded as an artifact (`.github/workflows/checks.yml:138-145`). The `publish-marketplace` job subsequently downloads and publishes this artifact to a dedicated `marketplace-latest` GitHub release on pushes to `main`.

For detailed marketplace packaging and release mechanics, see [Agent Marketplace Packaging](#6.4).

Sources:  
`.github/workflows/checks.yml:135-146`  

---

## Closing Notes

Together, these components form a cohesive automation suite ensuring that the OpenAI MCP Extensions codebase maintains high quality, reproducible releases, secure and trusted package publishing, and timely marketplace updates. The layered workflow approach allows for modular validation, efficient handling of package formats, and compliance with internal security policies using OIDC and fine-grained GitHub permissions.

Use the child pages linked below for detailed configuration, scripts, and usage examples:

- [CI Workflows](#6.1)  
- [Release Automation (release-please)](#6.2)  
- [Package Validation Scripts](#6.3)  
- [Agent Marketplace Packaging](#6.4)

---

