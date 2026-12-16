<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-uncompyle6 · page 5 Development and Contribution · fetched 2026-11-16 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.travis.yml](.travis.yml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/check-2.4-2.7-versions.sh](admin-tools/check-2.4-2.7-versions.sh)
- [admin-tools/check-3.0-3.2-versions.sh](admin-tools/check-3.0-3.2-versions.sh)
- [admin-tools/check-3.3-3.5-versions.sh](admin-tools/check-3.3-3.5-versions.sh)
- [admin-tools/check-3.6-3.10-versions.sh](admin-tools/check-3.6-3.10-versions.sh)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/checkout_common.sh](admin-tools/checkout_common.sh)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-3.6-3.10.sh](admin-tools/make-dist-3.6-3.10.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/merge-for-2.4.sh](admin-tools/merge-for-2.4.sh)
- [admin-tools/merge-for-3.0.sh](admin-tools/merge-for-3.0.sh)
- [admin-tools/merge-for-3.3.sh](admin-tools/merge-for-3.3.sh)
- [admin-tools/merge-for-3.6.sh](admin-tools/merge-for-3.6.sh)
- [admin-tools/pyenv-3.0-3.2-versions](admin-tools/pyenv-3.0-3.2-versions)
- [admin-tools/pyenv-3.6-3.10-versions](admin-tools/pyenv-3.6-3.10-versions)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-2.4.sh](admin-tools/setup-python-2.4.sh)
- [admin-tools/setup-python-3.0.sh](admin-tools/setup-python-3.0.sh)
- [admin-tools/setup-python-3.3.sh](admin-tools/setup-python-3.3.sh)
- [admin-tools/setup-python-3.6.sh](admin-tools/setup-python-3.6.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This page provides information for developers interested in contributing to `uncompyle6`, a cross-version Python bytecode decompiler. It covers setting up a development environment, bug reporting guidelines, CI/CD pipelines, and the complex multi-branch strategy required to support Python versions from 1.0 to 3.8+.

## Multi-Branch Strategy

Because of the vast differences in Python syntax and packaging (e.g., the shift from `easy_install` to `poetry` and `pip`), `uncompyle6` maintains several active branches. Developers must ensure they are working on the branch corresponding to the Python version they are using to *run* the decompiler.

| Branch | Python Version Range (Running) | Packaging Method |
| :--- | :--- | :--- |
| `master` | 3.11 and up | `poetry`, `pyproject.toml` |
| `python-3.6-to-3.10` | 3.6 through 3.10 | `setup.py`, `requirements.txt` |
| `python-3.3-to-3.5` | 3.3 through 3.5 | `setup.py` |
| `python-3.0-to-3.2` | 3.0 through 3.2 | `setup.py` |
| `python-2.4-to-2.7` | 2.4 through 2.7 | `setup.py`, `easy_install` legacy |

Sources: [README.rst:85-98](), [setup.py:11-25](), [pyproject.toml:43-46]()

For details on managing these environments, see [Python Environment Management](#5.3).

## Setting Up for Development

To contribute, clone the repository and install the package in editable mode. Note that dependencies like `xdis` and `spark-parser` are strictly versioned to ensure parsing stability.

```bash
# Example for master branch (Python 3.11+)
git clone https://github.com/rocky/python-uncompyle6.git
cd python-uncompyle6
pip install -e .
pip install -r requirements-dev.txt
```

Sources: [README.rst:142-143](), [.travis.yml:15-19](), [pyproject.toml:12-16]()

## Code Entity Space: Repository & Tooling

The following diagram bridges natural language concepts to specific code entities and scripts used during development.

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["uncompyle6.bin.uncompile:main_bin"]
        TOKEN["uncompyle6.bin.pydisassemble:main"]
    end

    subgraph "Development Tools (admin-tools/)"
        SETUP["setup-master.sh"]
        MERGE["merge-for-3.3.sh"]
        DIST["make-dist-newest.sh"]
        VERS["pyenv-versions"]
    end

    subgraph "Configuration"
        PYPROJ["pyproject.toml"]
        SETUP_PY["setup.py"]
        VERS_FILE["uncompyle6/version.py"]
    end

    CLI --- PYPROJ
    SETUP --- VERS
    DIST --- VERS_FILE
    MERGE --- SETUP_PY
```

Sources: [pyproject.toml:61-63](), [uncompyle6/version.py:17](), [admin-tools/setup-master.sh:1-20](), [admin-tools/merge-for-3.3.sh:1-5]()

## Bug Reporting

The project maintains a high bar for bug reports due to the inherent complexity of decompilation. A "good" bug report must be narrowed to a minimal reproducible example (typically under 30 lines of code).

**Key Requirements:**
- **Minimal Bytecode:** Attach a `.pyc` or a hex dump of the specific bytecode causing the failure.
- **Environment:** Specify the version of `uncompyle6` and `xdis` used.
- **Verification:** Confirm the bytecode is valid using `pydisasm -F extended`.

For the full protocol on narrowing issues and the hand-decompilation fallback, see [Bug Reporting](#5.1).

Sources: [HOW-TO-REPORT-A-BUG.md:68-78](), [.github/ISSUE_TEMPLATE/bug-report.md:10-22]()

## CI/CD Pipeline

The project utilizes multiple CI providers to ensure cross-platform and cross-version compatibility.

- **GitHub Actions:** Handles the primary matrix for Ubuntu, macOS, and Windows.
- **CircleCI:** Focuses on modern Python versions (e.g., 3.13) and runs intensive standard library tests.
- **Travis CI:** Historically used for testing Python 3.6 through 3.8.

### Pipeline Flow

```mermaid
flowchart LR
    subgraph "CI Providers"
        GHA["GitHub Actions<br>(ubuntu.yml)"]
        CCI["CircleCI<br>(config.yml)"]
        TRA["TravisCI<br>(.travis.yml)"]
    end

    subgraph "Verification Steps"
        LINT["Flake8/Lint"]
        CHECK["make check"]
        STDLIB["runtests.sh (stdlib)"]
    end

    GHA --> CHECK
    CCI --> STDLIB
    TRA --> LINT
    CHECK -->|"test_[p-z]*.py"| STDLIB
```

Sources: [.github/workflows/ubuntu.yml:1-30](), [.circleci/config.yml:18-20](), [.travis.yml:7-13](), [.circleci/config.yml:68-69]()

For details on the distribution scripts and version-specific wheel generation, see [CI/CD Pipeline](#5.2).

## Python Environment Management

Managing multiple Python versions is handled via `pyenv` and a suite of synchronization scripts in `admin-tools/`.

- **Branch Sync:** Scripts like `merge-for-3.6.sh` help propagate fixes across the version-specific branches.
- **Dependency Tracking:** Development versions of `xdis` and `spark-parser` are often required and managed via `checkout_common.sh`.

Sources: [admin-tools/setup-python-3.3.sh:9-20](), [admin-tools/checkout_common.sh:1-10](), [admin-tools/merge-for-3.6.sh:1-5]()

For a deep dive into the environment setup and branch merging strategy, see [Python Environment Management](#5.3).

---

