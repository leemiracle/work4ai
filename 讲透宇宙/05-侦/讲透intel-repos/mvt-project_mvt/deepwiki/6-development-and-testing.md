<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/development/custom_commands.md](docs/development/custom_commands.md)
- [docs/development/index.md](docs/development/index.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [src/mvt/ios/modules/mixed/calls.py](src/mvt/ios/modules/mixed/calls.py)
- [tests/test_cli_entry_points.py](tests/test_cli_entry_points.py)
- [uv.lock](uv.lock)

</details>



This page serves as a high-level guide for developers contributing to the Mobile Verification Toolkit (MVT). It covers project structure, build and configuration management, testing methodologies, and documentation practices. 

As a parent overview, this page introduces the core pillars of MVT's development environment. For detailed technical specifications, dependency lockfiles, custom tooling configurations, test execution specifics, and documentation pipelines, please refer to the child sections linked below.

Sources: [docs/development/index.md:1-22](), [pyproject.toml:1-127]()

## 6.1 Project Configuration

MVT relies on modern Python packaging standards, utilizing `pyproject.toml` as the primary configuration manifest and `uv` for lightning-fast dependency management and lockfile resolution (`uv.lock`) [pyproject.toml:1-52](). The build system leverages `setuptools` along with `setuptools_scm` to dynamically track package versions from git tags [pyproject.toml:75-77](). Console script entry points such as `mvt`, `mvt-ios`, and `mvt-android` map directly to their respective command-line execution groups [pyproject.toml:47-50]().

Tooling configurations for code quality, linting, and type safety—including `pytest`, `ruff`, and `mypy`—are centrally defined within `pyproject.toml` [pyproject.toml:85-114](). Additionally, developers use `Makefile` targets to orchestrate local installations, checks, and test runs consistently across environments.

For details, see [Project Configuration](#6.1).

Sources: [pyproject.toml:1-127](), [docs/development/index.md:5-22]()

```mermaid
graph TD
    subgraph "Project Manifest"
        PYPROJECT["pyproject.toml<br/>[project], [build-system], [tool.*]"]
        UV_LOCK["uv.lock<br/>Locked Dependencies"]
    end
    
    subgraph "Build & Packaging"
        SETUPTOOLS["setuptools & setuptools_scm<br/>Dynamic Versioning"]
        SCRIPTS["Entry Points<br/>mvt, mvt-ios, mvt-android"]
    end
    
    subgraph "Quality & Test Tools"
        RUFF["Ruff Linter"]
        MYPY["MyPy Type Checker"]
        PYTEST["Pytest Framework"]
    end
    
    PYPROJECT --> UV_LOCK
    PYPROJECT --> SETUPTOOLS
    PYPROJECT --> SCRIPTS
    PYPROJECT --> RUFF
    PYPROJECT --> MYPY
    PYPROJECT --> PYTEST
```
Sources: [pyproject.toml:1-127]()

## 6.2 Testing Framework

The MVT testing infrastructure is built upon `pytest`, organizing tests logically around platform-specific forensic modules, acquisition fixtures, and helper modules [pyproject.toml:90-93](). Configuration isolation and test environment setup are managed via `conftest.py` and reusable fixtures, ensuring tests run reliably without polluting local states or requiring live device hardware.

Test artifacts include mock iOS backups, Android extraction dumps, AndroidQF archives, and generated STIX2 indicators of compromise. Code coverage metrics are automatically computed and enforced through `pytest-cov`, providing visibility into untested code paths during local development and continuous integration runs [pyproject.toml:91]().

For details, see [Testing Framework](#6.2).

Sources: [pyproject.toml:90-93](), [.github/workflows/tests.yml:1-39]()

```mermaid
graph LR
    subgraph "Testing Suite"
        PYTEST_CFG["pytest.ini_options<br/>pyproject.toml"]
        TEST_DIR["tests/<br/>Platform Tests"]
    end
    
    subgraph "Fixtures & Artifacts"
        CONFTEST["conftest.py<br/>Config Isolation"]
        ARTIFACTS["Test Artifacts<br/>ios_backup, android_data, stix2"]
    end
    
    subgraph "Execution & Coverage"
        RUN_TESTS["pytest Execution"]
        COV_REPORT["pytest-cov<br/>Coverage Reports"]
    end
    
    PYTEST_CFG --> TEST_DIR
    TEST_DIR --> CONFTEST
    CONFTEST --> ARTIFACTS
    TEST_DIR --> RUN_TESTS
    RUN_TESTS --> COV_REPORT
```
Sources: [pyproject.toml:90-93](), [.github/workflows/tests.yml:1-39]()

## 6.3 Documentation System

MVT maintains comprehensive documentation using MkDocs combined with the Material theme (`mkdocs-material`), providing an intuitive and accessible guide for forensic researchers and developers alike [mkdocs.yml:1-21](). The documentation structure is governed by `mkdocs.yml`, mapping navigation across welcome guides, installation tutorials, platform-specific forensic methodologies for iOS and Android, and developer guidelines [mkdocs.yml:29-57]().

Integration with Read the Docs ensures seamless building and deployment of the documentation site on every commit. Furthermore, specialized methodology documents for iOS and Android forensic analysis are maintained alongside API references generated automatically via `mkdocstrings` [mkdocs.yml:22-24]().

For details, see [Documentation System](#6.3).

Sources: [mkdocs.yml:1-57](), [.readthedocs.yaml:1-20]()

```mermaid
graph TB
    subgraph "Documentation Source"
        MKDOCS_YML["mkdocs.yml<br/>Navigation & Theme"]
        DOCS_DIR["docs/<br/>Markdown Files"]
    end
    
    subgraph "Generation Pipeline"
        MKDOCS["MkDocs Engine"]
        MATERIAL["Material Theme & mkdocstrings"]
    end
    
    subgraph "Publishing"
        RTD["Read the Docs Integration"]
        SITE["docs.mvt.re"]
    end
    
    MKDOCS_YML --> MKDOCS
    DOCS_DIR --> MKDOCS
    MKDOCS --> MATERIAL
    MKDOCS --> RTD
    RTD --> SITE
```
Sources: [mkdocs.yml:1-57](), [.readthedocs.yaml:1-20]()

---

