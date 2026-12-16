<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 13 Development, Testing, and Tooling · fetched 2026-11-12 -->

# Development, Testing, and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/python-versions.json](.github/python-versions.json)
- [.github/scripts/check_python_versions.py](.github/scripts/check_python_versions.py)
- [CLAUDE.md](CLAUDE.md)
- [asv.conf.json](asv.conf.json)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/reference/pybroker.indicator.rst](docs/source/reference/pybroker.indicator.rst)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)

</details>



This page provides an architectural overview of the development, testing, and tooling infrastructure supporting PyBroker [CLAUDE.md:1-26](). PyBroker relies on a strict modular layering ladder, automated quality gates, performance benchmarking, localized documentation builds, and structured agent skills [CLAUDE.md:84-126](). 

As a parent page, this document summarizes high-level sub-topics and links to detailed child pages for complete implementation specifics.

For comprehensive coverage, refer to the following child pages:
- [CI/CD Pipelines](#13.1) — GitHub Actions workflows, version matrix resolution, security auditing, and release publishing.
- [Testing and Benchmarking](#13.2) — The `pytest` suite, `tox` environments, and ASV benchmarking regression gates.
- [Documentation Build and Localization](#13.3) — Sphinx documentation pipeline, Jupyter notebook integration, and `zh_CN` localization.
- [Agent Skills](#13.4) — Layout of the `skills/` directory, domain-specific agent assets, and automated reference generation.

---

## 1. Repository Layout and Build Tooling

PyBroker's codebase is organized into core source modules (`src/pybroker/`), test suites (`tests/`), benchmarks (`benchmarks/`), and agent skills (`skills/`) [CLAUDE.md:21-25](). Configuration is centralized across `setup.cfg`, `pyproject.toml`, and `.github/python-versions.json` [setup.cfg:1-118](), [.github/python-versions.json:1-14]().

The single source of truth for supported Python interpreters is enforced across packaging and CI files via consistency validation scripts [-.github/scripts/check_python_versions.py:1-192]().

```mermaid
graph TB
    subgraph "Root Repository"
        setup["setup.cfg"]
        pyproject["pyproject.toml"]
        ssot[".github/python-versions.json"]
        asv["asv.conf.json"]
    end
    
    subgraph "Source & Tooling"
        src["src/pybroker/"]
        tests["tests/"]
        bench["benchmarks/"]
        skills["skills/"]
    end
    
    ssot -->|Enforces Matrix| setup
    ssot -->|Enforces Python| asv
    setup -->|Defines Tox Envs| tox["tox Environments"]
    pyproject -->|Configures Ruff| ruff["Lint / Format"]
```

**Sources:** [setup.cfg:1-118](), [.github/python-versions.json:1-14](), [.github/scripts/check_python_versions.py:1-192]()

---

## 2. CI/CD Pipelines

Continuous integration and deployment are orchestrated through automated GitHub Actions workflows that execute rigorous quality checks on every push and schedule [CLAUDE.md:41-46](). Code must successfully pass formatting (`ruff format`), linting (`ruff check`), type checking (`mypy`), and the multi-version test matrix before merging [CLAUDE.md:41-46]().

For detailed documentation on workflow definitions, version matrix resolution, and automated PyPI release publishing, see [CI/CD Pipelines](#13.1).

**Sources:** [setup.cfg:66-96](), [.github/python-versions.json:1-14]()

---

## 3. Testing and Benchmarking

PyBroker uses `pytest` for functional and unit validation across thousands of assertions, supported by parallel execution (`pytest-xdist`) and randomized ordering (`pytest-randomly`) [CLAUDE.md:33-40](). Performance regressions are tracked using Airspeed Velocity (ASV) benchmarks with a dual-axis regression gate that monitors execution speed across core Numba-accelerated loops [CLAUDE.md:47-53]().

For detailed information on test fixtures, `tox` test environments, and benchmark gate thresholds, see [Testing and Benchmarking](#13.2).

**Sources:** [setup.cfg:44-118](), [asv.conf.json:1-24]()

---

## 4. Documentation Build and Localization

Documentation is compiled using Sphinx via `tox -e docs` [setup.cfg:97-103](), incorporating MyParsers, interactive Jupyter notebooks via `nbsphinx`, and automated API stub generation [docs/source/conf.py:57-78](). The build pipeline runs under strict warnings-as-errors (`-W`) conditions [CLAUDE.md:54-60]() and supports multi-language gettext localization for Chinese (`zh_CN`) [docs/source/conf.py:107-112]().

For complete details on Sphinx extensions, `conf.py` overrides, and localization workflows, see [Documentation Build and Localization](#13.3).

**Sources:** [setup.cfg:97-103](), [docs/source/conf.py:1-123]()

---

## 5. Agent Skills

The `skills/` directory contains structured, domain-specific instruction sets and reference assets designed for AI coding agents. These include specialized modules for strategy creation, indicator design, model training, multi-interval handling, and rotational trading [CLAUDE.md:21-25](). References and assets within these directories are programmatically synchronized using generation scripts.

For instructions on working with skill definitions, referencing assets, and executing `gen_skill_refs.py`, see [Agent Skills](#13.4).

**Sources:** [CLAUDE.md:21-26]()

---

