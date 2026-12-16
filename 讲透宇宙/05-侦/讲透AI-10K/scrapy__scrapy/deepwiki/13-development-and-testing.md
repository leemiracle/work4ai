<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 13 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/_ext/scrapydocs.py](docs/_ext/scrapydocs.py)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.in](docs/requirements.in)
- [docs/requirements.txt](docs/requirements.txt)
- [tox.ini](tox.ini)

</details>



This page is the entry point for Scrapy's development workflow — covering the test infrastructure, contribution process, code quality tooling, and deprecation policies that apply to the Scrapy framework itself. This is distinct from documentation about _using_ Scrapy's test utilities in your own spiders or projects.

Detailed coverage of each area is split across three sub-pages:

- **Testing Infrastructure** — Explains tox environments, pytest configuration, test matrices, CI/CD workflows, mockserver, mypy type-checking tests (`tests_typing/`), and reactor-specific test suites. For details, see [Testing Infrastructure](#13.1).
- **Contributing to Scrapy** — Documents contribution guidelines, code style, pre-commit hooks, pull request process, and Scrapy Enhancement Proposals (SEPs) in the `sep/` directory. For details, see [Contributing to Scrapy](#13.2).
- **Deprecation and Migration Guide** — Reference for deprecated features, migration paths from Deferreds to coroutines, and breaking changes. For details, see [Deprecation and Migration Guide](#13.3).

---

## Repository Layout for Development

The repository has several top-level directories and files relevant to development and testing:

| Path | Role |
|---|---|
| `tox.ini` | All test environment definitions and dependency sets [tox.ini:1-234]() |
| `pyproject.toml` | Build system requirements and tool configurations (referenced in test commands) [tox.ini:67-67]() |
| `tests/` | Full framework test suite including spiders and mock servers [tox.ini:67-67]() |
| `tests_typing/` | Mypy type-checking specific tests using `pytest-mypy-testing` [tox.ini:101-109]() |
| `docs/` | Sphinx documentation source and configuration [docs/conf.py:1-188]() |
| `scrapy/` | Library source code, also tested via `--doctest-modules` [tox.ini:67-67]() |
| `.pre-commit-config.yaml` | Configuration for automated linting and formatting hooks [.pre-commit-config.yaml:1-37]() |

Sources: [tox.ini:1-234](), [.pre-commit-config.yaml:1-37](), [docs/conf.py:1-188]()

---

## Toolchain Overview

The development workflow depends on a suite of automated tools coordinated primarily through `tox`.

**Development Toolchain Integration**

```mermaid
flowchart TD
    dev["Developer Workstation"]
    tox["tox\n(Environment Manager)"]
    pytest["pytest\n(Test Runner)"]
    mypy["mypy\n(Type Checker)"]
    pylint["pylint\n(Static Analysis)"]
    sphinx["sphinx-build\n(Docs Builder)"]
    twine["twine\n(Package Check)"]
    precommit["pre-commit\n(Linting Hooks)"]
    ruff["ruff-check/format\n(Fast Linter/Formatter)"]

    dev --> tox
    tox --> precommit
    tox --> pytest
    tox --> mypy
    tox --> pylint
    tox --> sphinx
    tox --> twine
    precommit --> ruff
```

Sources: [tox.ini:6-135](), [.pre-commit-config.yaml:7-37]()

---

## Tox Environments

The `tox.ini` defines a comprehensive set of named environments. The default `envlist` used for local development includes quality checks, typing, documentation, and various test matrices [tox.ini:10-34]().

### Core Test Environments

| Environment | Python | Purpose |
|---|---|---|
| `py{310-315}` | 3.10-3.15 | Full test suite with coverage and doctests [tox.ini:26-67]() |
| `min` | 3.10 | Tests against minimum supported dependency versions [tox.ini:136-167]() |
| `extra-deps` | system | Tests with optional deps (Pillow, boto3, httpx2, etc.) [tox.ini:177-191]() |
| `default-reactor` | system | Forces Twisted's default reactor [tox.ini:28-28]() |
| `no-reactor` | system | Tests without Twisted reactor [tox.ini:29-30]() |
| `pypy3` | PyPy 3 | CPython-independent test run [tox.ini:32-33]() |

Sources: [tox.ini:26-234]()

### Static Analysis and Typing

| Environment | Tool | Targets |
|---|---|---|
| `pre-commit` | `pre-commit` | Runs all hooks including `ruff` and `blacken-docs` [tox.ini:110-116]() |
| `pylint` | `pylint==4.0.6` | `conftest.py`, `docs`, `extras`, `scrapy`, `tests` [tox.ini:117-126]() |
| `mypy` | `mypy==2.1.0` | `scrapy` and `tests` directories [tox.ini:69-100]() |
| `mypy-tests` | `pytest-mypy-testing` | `tests_typing` directory [tox.ini:101-109]() |

Sources: [tox.ini:69-126](), [.pre-commit-config.yaml:8-37]()

---

## CI/CD Infrastructure

Scrapy uses GitHub Actions to ensure cross-platform compatibility across Ubuntu, macOS, and Windows. Automated checks are triggered on push to `master` and pull requests.

**CI Workflow to Code Mapping**

```mermaid
flowchart LR
    subgraph GitHub_Actions ["GitHub Actions Workflows"]
        ubuntu[".github/workflows/tests-ubuntu.yml"]
        windows[".github/workflows/tests-windows.yml"]
        macos[".github/workflows/tests-macos.yml"]
        checks[".github/workflows/checks.yml"]
    end

    subgraph Tox_Envs ["Tox Environments (tox.ini)"]
        py_env["[testenv]"]
        min_env["[testenv:min]"]
        mypy_env["[testenv:mypy]"]
        pylint_env["[testenv:pylint]"]
        docs_env["[testenv:docs]"]
    end

    ubuntu --> py_env
    ubuntu --> min_env
    windows --> py_env
    macos --> py_env
    checks --> mypy_env
    checks --> pylint_env
    checks --> docs_env
```

Sources: [tox.ini:10-34]()

---

## Test Dependencies and Matrix

### Base Requirements
The `[test-requirements]` block defines the requirements for testing the core framework, including `pytest >= 8.4.1`, `coverage >= 7.10.6`, and `pytest-twisted >= 1.14.3` [tox.ini:37-56]().

### Optional Dependency Matrix
Optional features are tested in the `extra-deps` environment:
- **Media:** `Pillow` for Images [tox.ini:181-181]()
- **Storage:** `boto3` (S3) and `google-cloud-storage` (GCS) [tox.ini:183-185]()
- **Network:** `Twisted[http2]` and `httpx2[http2,socks]` [tox.ini:182-186]()
- **Parsing:** `robotexclusionrulesparser` [tox.ini:189-189]()

Sources: [tox.ini:177-213](), [docs/requirements.txt:1-202]()

---

## Testing and Documentation Utilities

The test suite and documentation build provide several specialized utilities:

- **S3 Testing:** Configured via environment variables like `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` passed into the test environment [tox.ini:61-63]().
- **Type Checking:** Specialized tests for static typing are located in `tests_typing/` using `pytest-mypy-testing` [tox.ini:101-109]() and `mypy` [tox.ini:69-100]().
- **Documentation Requirements:** The documentation build environment uses a detailed set of dependencies including `sphinx`, `sphinx-rtd-theme`, and `sphinx-scrapy` [docs/requirements.txt:130-163]().
- **Custom Sphinx Roles:** Scrapy uses custom roles in `docs/_ext/scrapydocs.py` such as `source_role` to link to GitHub source code and `commit_role` for git hashes [docs/_ext/scrapydocs.py:132-154]().

Sources: [tox.ini:37-109](), [docs/requirements.txt:1-202](), [docs/_ext/scrapydocs.py:132-154]()

---

## Quick Reference: Common Tox Commands

| Task | Command |
|---|---|
| Run all default environments | `tox` |
| Run only the test suite (Python 3.14) | `tox -e py314` |
| Run with minimum deps | `tox -e min` |
| Type check | `tox -e mypy` |
| Lint | `tox -e pylint` |
| Format / pre-commit | `tox -e pre-commit` |
| Build HTML docs | `tox -e docs` |
| Check distribution package | `tox -e twinecheck` |

Sources: [tox.ini:1-34](), [tox.ini:127-135]()

---

