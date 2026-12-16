<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · page 5 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/akshare_enhancement.yml](.github/ISSUE_TEMPLATE/akshare_enhancement.yml)
- [.github/ISSUE_TEMPLATE/akshare_report.yml](.github/ISSUE_TEMPLATE/akshare_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



**Purpose and Scope**: This page serves as a high-level guide for contributors and developers working on the AKShare codebase. It outlines the repository structure, build system, dependency management, code style rules, testing practices, CI/CD pipelines, and documentation standards. For granular technical specifications, refer to the child pages linked below.

```mermaid
graph TB
    subgraph "Contribution Lifecycle"
        SETUP["5.1 Build System, Dependencies & Code Style<br/>pyproject.toml, uv/uv.lock, ruff, pre-commit"]
        TEST["5.2 Testing Infrastructure<br/>pytest, conftest, registry, HTTP & TLS tests"]
        DOCS["5.4 Documentation Site Build<br/>Sphinx, pydata theme, myst-parser, llms.txt"]
        CICD["5.3 CI/CD, Release & Versioning<br/>GitHub Actions, PyPI trusted publishing, _version.py"]
    end
    
    SETUP --> TEST
    TEST --> DOCS
    DOCS --> CICD
```
**Development and Contribution Architecture**
Sources: [pyproject.toml:1-86](), [.pre-commit-config.yaml:1-69]()

---

## 5.1. Build System, Dependencies and Code Style

AKShare uses `pyproject.toml` [pyproject.toml:1-213]() for project metadata, build requirements (`setuptools`), and configuration of development tools like `ruff`. Dependency management relies on `uv` and `uv.lock` [uv.lock:1-74](), utilizing PEP 735 dependency groups (`test`, `lint`, `dev`) rather than legacy extras to avoid polluting end-user installations [pyproject.toml:61-86]().

Code style and formatting are strictly enforced via `ruff` and local pre-commit hooks defined in `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-69](). This includes lint rules for banned HTTP APIs (`TID251`) requiring requests to go through `akshare.utils.http` [pyproject.toml:170-188](), as well as automated checks for Chinese punctuation formatting via `scripts/check_punctuation.py` [.pre-commit-config.yaml:51-63]().

For detailed instructions on setting up the build environment, configuring `uv`, and adhering to lint rules, see [Build System, Dependencies and Code Style](#5.1).

Sources: [pyproject.toml:1-213](), [uv.lock:1-74](), [.pre-commit-config.yaml:1-69]()

---

## 5.2. Testing Infrastructure

The testing suite under `tests/` ensures the correctness and resilience of AKShare's numerous financial data interfaces. It makes use of `pytest` alongside custom fixtures in `conftest.py` to handle setup, offline interface registry verification, and mocks for network communication.

Key testing vectors include HTTP retry mechanisms, TLS certificate verification rules, JavaScript engine decoding via `mini-racer`, and `jsonish` response parsers. Contributors are expected to run the test suite locally prior to submitting pull requests to verify that upstream website structural changes have not broken existing parsers.

For a complete breakdown of test fixtures, registry tests, and test execution commands, see [Testing Infrastructure](#5.2).

Sources: [pyproject.toml:72](), [uv.lock:44-46]()

---

## 5.3. CI/CD, Release and Versioning

AKShare automates its quality control, packaging, and deployment workflows using GitHub Actions. Pull requests and pushes trigger validation workflows that execute `ruff` checks and `pytest` runs across a Python version matrix. Dependabot manages dependency updates.

Releases follow a semantic versioning scheme anchored by `akshare/_version.py` [pyproject.toml:96-97](). Deployment to PyPI utilizes trusted publishing workflows, accompanied by automated checks via `scripts/check_release.py` and changelog generation.

For details on the CI/CD pipeline, PyPI publishing configuration, and release automation scripts, see [CI/CD, Release and Versioning](#5.3).

Sources: [pyproject.toml:96-97](), [.readthedocs.yaml:1-17]()

---

## 5.4. Documentation Site Build

The AKShare documentation site is built using Sphinx, leveraging the `pydata-sphinx-theme`, `myst-parser` for Markdown support, custom CSS, redirects, and automated generation of `llms.txt`. Documentation files (`docs/`) also maintain strict interface dictionary conventions (`docs/data/`) that map input and output parameters for every data function.

Build instructions and configuration details are coordinated via `docs/conf.py` and `.readthedocs.yaml` [.readthedocs.yaml:1-17]().

For comprehensive documentation building guides and template standards, see [Documentation Site Build](#5.4).

Sources: [.readthedocs.yaml:1-17]()

---

