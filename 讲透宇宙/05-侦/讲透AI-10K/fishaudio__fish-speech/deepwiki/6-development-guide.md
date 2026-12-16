<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This page outlines the developer workflow, contribution standards, testing suites, CI/CD pipelines, and documentation infrastructure for Fish Speech. 

For deep dives into specific areas, refer to the following child pages:
- **[Testing](#6.1)**: Comprehensive breakdown of the test suite (`tests/`), covering active KV attention, Drama 3 chunking, FishOmni backbone and generation, server testing, and visualization scripts.
- **[CI/CD and GitHub Workflows](#6.2)**: Documentation of automated pipelines under `.github/workflows` (such as `build-docker-image.yml`, `docs.yml`, and `stale.yml`), alongside issue and PR templates.
- **[Documentation Site and Translations](#6.3)**: Guide to the MkDocs Material setup, internationalization plugin, per-language doc trees, and translated README workflows.
- **[Development Tools and Utilities](#6.4)**: Details on pre-commit hooks, type-checking configurations (`pyrightconfig.json`), project root markers, and utility modules in `fish_speech/utils/`.

---

## Development Workflow Overview

Fish Speech uses modern tooling to ensure code quality, type safety, and reproducible builds. Developers rely on pre-commit hooks to automate formatting and linting prior to committing code.

### Code Quality and Automation

The project enforces strict code style standards using `isort` and `black` configured via `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-25]().

```mermaid
graph TD
    subgraph "Local_Development"
        dev_code["Developer Code"] --> pc_run["pre-commit run"]
        pc_run --> isort_hook["isort --profile=black"]
        isort_hook --> black_hook["black formatter"]
        black_hook --> check_hooks["YAML/JSON/End-of-file Validators"]
        check_hooks --> size_hook["check-added-large-files (5MB limit)"]
    end

    subgraph "Codebase_Standards"
        isort_hook -.-> isort_cfg[".pre-commit-config.yaml:5-9"]
        black_hook -.-> black_cfg[".pre-commit-config.yaml:11-15"]
        size_hook -.-> size_cfg[".pre-commit-config.yaml:24-25"]
    end

    size_hook --> commit_success["Git Commit Success"]
```

Sources: [.pre-commit-config.yaml:1-25]()

For details on configuration markers and auxiliary utilities, see [Development Tools and Utilities](#6.4).

---

## Testing

The test suite validates individual model components, generation logic, and server integrations. 

For details on running the test suite and specific test modules, see [Testing](#6.1).

---

## CI/CD and GitHub Workflows

Automated pipelines handle multi-backend Docker image builds, documentation deployments, and issue hygiene. 

For details on workflow definitions and pull request templates, see [CI/CD and GitHub Workflows](#6.2).

---

## Documentation Site and Translations

The documentation is built with MkDocs Material and supports multi-language trees to serve a global community.

For details on localization workflows and site configuration, see [Documentation Site and Translations](#6.3).

Sources: [.pre-commit-config.yaml:1-25](), [.github/pull_request_template.md:1-7]()

---

