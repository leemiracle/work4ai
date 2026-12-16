<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · page 7 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev-standard.mdc](.cursor/rules/dev-standard.mdc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.flaskenv](.flaskenv)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/cosmetic.md](.github/ISSUE_TEMPLATE/cosmetic.md)
- [.github/ISSUE_TEMPLATE/sip.md](.github/ISSUE_TEMPLATE/sip.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG/3.1.3.md](CHANGELOG/3.1.3.md)
- [CHANGELOG/4.0.1.md](CHANGELOG/4.0.1.md)
- [CHANGELOG/4.0.2.md](CHANGELOG/4.0.2.md)
- [CHANGELOG/4.1.0.md](CHANGELOG/4.1.0.md)
- [CHANGELOG/4.1.1.md](CHANGELOG/4.1.1.md)
- [CHANGELOG/4.1.2.md](CHANGELOG/4.1.2.md)
- [CHANGELOG/4.1.3.md](CHANGELOG/4.1.3.md)
- [CHANGELOG/4.1.4.md](CHANGELOG/4.1.4.md)
- [CHANGELOG/6.0.0.md](CHANGELOG/6.0.0.md)
- [CHANGELOG/6.1.0.md](CHANGELOG/6.1.0.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GEMINI.md](GEMINI.md)
- [GPT.md](GPT.md)
- [RELEASING/Dockerfile.from_local_tarball](RELEASING/Dockerfile.from_local_tarball)
- [RELEASING/Dockerfile.from_svn_tarball](RELEASING/Dockerfile.from_svn_tarball)
- [RELEASING/Dockerfile.make_docs](RELEASING/Dockerfile.make_docs)
- [RELEASING/Dockerfile.make_tarball](RELEASING/Dockerfile.make_tarball)
- [RELEASING/README.md](RELEASING/README.md)
- [RELEASING/from_tarball_entrypoint.sh](RELEASING/from_tarball_entrypoint.sh)
- [SECURITY.md](SECURITY.md)
- [docker/pythonpath_dev/superset_config.py](docker/pythonpath_dev/superset_config.py)
- [docs/developer_docs/guidelines/frontend/component-style-guidelines.md](docs/developer_docs/guidelines/frontend/component-style-guidelines.md)
- [superset/daos/key_value.py](superset/daos/key_value.py)
- [superset/key_value/commands/__init__.py](superset/key_value/commands/__init__.py)
- [superset/key_value/commands/prune.py](superset/key_value/commands/prune.py)
- [tests/unit_tests/key_value/prune_test.py](tests/unit_tests/key_value/prune_test.py)

</details>



This page serves as a high-level guide for developers contributing to Apache Superset [CONTRIBUTING.md:1-38](). It outlines the repository architecture, contribution lifecycle, and engineering standards. For operational rules and AI-assisted workflows, developers should also consult `AGENTS.md` [AGENTS.md:1-22]().

As a parent page, this document provides an architectural overview and links to detailed child pages:
- **[Development Workflow](#7.1)** — Step-by-step setup guides using Docker, local environments, Python dependency management via `uv`, frontend hot reloading, pre-commit hooks, debugging tools, and GitHub Codespaces (`.devcontainer/`) support.
- **[Testing and Code Quality](#7.2)** — Comprehensive testing infrastructure documentation covering Jest for frontend, `pytest` for backend unit and integration tests, Cypress/Playwright E2E tests, and linting with OXLint and Ruff.
- **[CI/CD Pipelines and Release Process](#7.3)** — GitHub Actions automation workflows, repository governance via `.github/CODEOWNERS` and `.asf.yaml`, and the Apache release process documented in `RELEASING/` alongside `CHANGELOG.md` generation.
- **[Extension Development](#7.4)** — Guide for building custom chart plugins, database engine specs, backend/frontend extensions using `@apache-superset/core` and `superset-extensions-cli`, and runtime extension management in `superset/extensions/`.

## Repository Architecture and Component Mapping

Apache Superset is structured as a monorepo containing a Flask-based Python backend (`superset/`) and a React/TypeScript frontend (`superset-frontend/`) organized as npm workspaces [superset-frontend/package.json:34-38](). 

### System Entity Mapping
The following diagram bridges natural language concepts to their precise code entities within the repository layout:

```mermaid
graph TD
    subgraph "Natural Language Space"
        API["Backend REST API"]
        UI["React Frontend UI"]
        Core["Shared UI Packages"]
        Viz["Visualization Plugins"]
        Release["Apache Release Process"]
    end

    subgraph "Code Entity Space"
        API_Code["superset/"]
        UI_Code["superset-frontend/src/"]
        Core_Code["superset-frontend/packages/"]
        Viz_Code["superset-frontend/plugins/"]
        Release_Docs["RELEASING/"]
        
        API_Cmd["superset/commands/"]
        API_Models["superset/models/"]
        UI_App["superset-frontend/src/views/App.tsx"]
        Config_Py["superset/config.py"]
    end

    API --> API_Code
    UI --> UI_Code
    Core --> Core_Code
    Viz --> Viz_Code
    Release --> Release_Docs

    API_Code --> API_Cmd
    API_Code --> API_Models
    API_Code --> Config_Py
    UI_Code --> UI_App
```
**Sources:** [superset-frontend/package.json:34-38](), [pyproject.toml:22-38](), [RELEASING/README.md:1-30](), [.github/CODEOWNERS:1-29]()

## 7.1. Development Workflow

The development environment can be configured via Docker Compose, local installations, or GitHub Codespaces. The setup integrates backend Python services with a Webpack-powered frontend development server [docker/pythonpath_dev/superset_config.py:1-40](). 

Before committing code, developers must run `pre-commit` locally to ensure code formatting, type safety via MyPy, and linting standards are met [AGENTS.md:5-22](). For detailed setup instructions, troubleshooting, and container configuration, see [Development Workflow](#7.1).

**Sources:** [.devcontainer/Dockerfile:1-20](), [docker/pythonpath_dev/superset_config.py:1-40](), [AGENTS.md:1-22]()

## 7.2. Testing and Code Quality

Superset maintains rigorous quality gates across both stack layers. Frontend unit tests utilize Jest and React Testing Library, while backend tests run via `pytest` across multiple database engines [tests/unit_tests/key_value/prune_test.py:1-25](). End-to-end (E2E) verification is transitioning towards Playwright alongside existing Cypress workflows [AGENTS.md:45-51]().

Code quality is continuously enforced in pull requests through automated linters (Ruff, OXLint, ESLint) and security checks governed by repository configuration files and code owners [.github/CODEOWNERS:1-29](). For full details on writing and executing tests, see [Testing and Code Quality](#7.2).

**Sources:** [.github/CODEOWNERS:1-29](), [AGENTS.md:33-61](), [tests/unit_tests/key_value/prune_test.py:1-25]()

## 7.3. CI/CD Pipelines and Release Process

Continuous Integration workflows execute via GitHub Actions to handle build verification, test execution, security scans, and documentation generation. Repository automation is controlled via `.github/CODEOWNERS` and `.asf.yaml` [.github/CODEOWNERS:1-29]().

Release management follows the official Apache Software Foundation process documented in `RELEASING/`, involving GPG key signing, source tarball preparation, community voting, and changelog generation (`CHANGELOG.md`) [RELEASING/README.md:1-50](), [CHANGELOG.md:1-53](). For comprehensive pipeline documentation and release steps, see [CI/CD Pipelines and Release Process](#7.3).

**Sources:** [.github/CODEOWNERS:1-29](), [RELEASING/README.md:1-50](), [CHANGELOG.md:1-53]()

## 7.4. Extension Development

Superset provides robust extension points for custom chart plugins, database engine specs, and backend/frontend extensions. Extensions leverage `@apache-superset/core` components and can be scaffolded using `superset-extensions-cli` [.github/CODEOWNERS:1-26](). 

The runtime extension discovery and storage mechanism operates through `superset/extensions/`, loading user-defined plugins dynamically based on feature flag configurations [.github/CODEOWNERS:1-26](), [docker/pythonpath_dev/superset_config.py:120-125](). For step-by-step guides on building and registering custom extensions, see [Extension Development](#7.4).

**Sources:** [.github/CODEOWNERS:1-26](), [docker/pythonpath_dev/superset_config.py:120-125]()

---

