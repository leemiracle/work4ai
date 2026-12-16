<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 9 Versioning and Releases · fetched 2026-11-17 -->

# Versioning and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.rst](CHANGELOG.rst)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/releases/index.rst](docs/source/releases/index.rst)
- [docs/source/releases/v0.1.x.rst](docs/source/releases/v0.1.x.rst)
- [docs/source/releases/v0.2.x.rst](docs/source/releases/v0.2.x.rst)
- [docs/source/releases/v0.3.x.rst](docs/source/releases/v0.3.x.rst)
- [docs/source/releases/v0.4.x.rst](docs/source/releases/v0.4.x.rst)
- [docs/source/releases/v2.0.rst](docs/source/releases/v2.0.rst)
- [docs/source/releases/v2.1.rst](docs/source/releases/v2.1.rst)
- [docs/source/releases/v3.1.rst](docs/source/releases/v3.1.rst)
- [docs/source/releases/v3.2.2.rst](docs/source/releases/v3.2.2.rst)
- [docs/source/releases/v3.2.3.rst](docs/source/releases/v3.2.3.rst)
- [docs/source/releases/v3.2.4.rst](docs/source/releases/v3.2.4.rst)
- [docs/source/releases/v3.2.rst](docs/source/releases/v3.2.rst)
- [docs/source/releases/v4.0.rst](docs/source/releases/v4.0.rst)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sandbox/settings.py](sandbox/settings.py)
- [sandbox/urls.py](sandbox/urls.py)
- [setup.py](setup.py)
- [src/oscar/__init__.py](src/oscar/__init__.py)
- [tests/settings.py](tests/settings.py)
- [tox.ini](tox.ini)

</details>



This page provides technical information about Django Oscar's versioning system, release cycle, and compatibility with Django and Python versions. Django Oscar follows a structured release cadence, including Long-term support (LTS) versions.

## Version Numbering Schema

Django Oscar follows a semantic versioning approach with the format `MAJOR.MINOR.PATCH` followed by an optional prerelease identifier.

```mermaid
graph TD
    ["Version Components"] --> V4["4.1.0-final"]
    V4 --> VM["Major (4): Breaking API changes"]
    V4 --> VMIN["Minor (1): New features, non-breaking"]
    V4 --> VP["Patch (0): Bug fixes only"]
    V4 --> VR["Release Type (final/alpha/beta/rc)"]
```

The version number is defined in the core `__init__.py` file:

```python
# Use 'alpha', 'beta', 'rc' or 'final' as the 4th element to indicate release type.
VERSION = (4, 1, 0, "final")
```

Sources: [src/oscar/__init__.py:1-2]()

### Version Functions

Oscar provides two utility functions to programmatically retrieve version information:

*   `get_short_version()`: Returns the `MAJOR.MINOR` string. [src/oscar/__init__.py:5-7]()
*   `get_version()`: Returns the full version string, including patch levels and prerelease tags (e.g., "4.1.0" or "4.1.0a1"). [src/oscar/__init__.py:9-21]()

## Release History

Django Oscar has evolved through several major versions. The project maintains a detailed history of release notes for every version published to PyPI.

```mermaid
timeline
    title "Django Oscar Release Timeline"
    "v1.x" : "Django 1.7-1.11 support" : "Initial stable architecture"
    "v2.x" : "Django 2.2 support" : "Python 2.7 dropped" : "AppConfig refactor"
    "v3.x" : "Django 3.2-4.2 support" : "LTS Strategy" : "JSONField migration"
    "v4.x" : "Django 4.2-6.0 support" : "Current major branch" : "Modernized CI"
```

Sources: [docs/source/releases/index.rst:7-213](), [README.rst:94-113]()

## Version Compatibility

### Django & Python Support Matrix

Compatibility is strictly enforced via the CI test matrix. Production environments are officially supported only on **PostgreSQL**.

| Oscar Version | Django Versions | Python Versions | Support Status |
| :--- | :--- | :--- | :--- |
| **4.1 (Current)** | 4.2, 5.2, 6.0 | 3.10, 3.11, 3.12, 3.13 | Active |
| **3.2 LTS** | 3.2, 4.0, 4.1, 4.2 | 3.8, 3.9, 3.10, 3.11 | Until Jan 2026 |
| **2.2 LTS** | 2.2 | 3.5, 3.6, 3.7, 3.8 | EOL (Aug 2023) |

For detailed platform constraints and the full test matrix, see [Version Compatibility](#9.1).

Sources: [README.rst:99-110](), [.github/workflows/test.yml:16-34](), [tox.ini:1-14]()

### Code-to-Environment Association

The following diagram bridges the CI configuration to the supported runtime entities:

```mermaid
graph TD
    subgraph "CI Entity Space (tox.ini / test.yml)"
        TOX["tox.ini [envlist]"]
        GHA["test.yml [matrix]"]
    end

    subgraph "Code Entity Space (src/oscar/)"
        INIT["__init__.py [VERSION]"]
        REQ["setup.py [install_requires]"]
    end

    subgraph "Runtime Space"
        PY312["Python 3.12"]
        DJ42["Django 4.2"]
        DJ52["Django 5.2"]
        PSQL["PostgreSQL 14"]
    end

    TOX --> PY312
    GHA --> DJ42
    GHA --> DJ52
    GHA --> PSQL
    INIT -.-> TOX
    REQ -.-> GHA
```

Sources: [tox.ini:1-5](), [.github/workflows/test.yml:16-44](), [src/oscar/__init__.py:2](), [setup.py:22-28]()

## Release Cycle and Maintenance

### Support Policy
Oscar designates specific releases as **Long-term support (LTS)**. These versions receive security updates and data loss bug fixes for **3 years** from their release date. [README.rst:111-113]()

### Maintenance Tools
The codebase includes a `Makefile` to streamline the release process, including translation compilation and package bundling.

```bash
# Common release commands
make compile_translations  # Generate .mo files
make package               # Build sdist and bdist_wheel
make release               # Upload to PyPI via twine
```

Sources: [Makefile:98-128]()

## Major Changes Between Versions

Each major version transition involves architectural shifts. Key milestones include:
*   **v2.0**: Significant refactor of app configuration and migration of forked apps. [docs/source/releases/v2.0.rst:11-14]()
*   **v3.1**: Decoupling of offers and vouchers.
*   **v3.2**: Migration of attribute values to `JSONField`.
*   **v4.0**: Modernization for Django 4.2+ and removal of older compatibility shims.

For a comprehensive summary of shifts in logic and model structures, see [Major Changes Between Versions](#9.2).

## Package Metadata

The project identity and version are synchronized across multiple metadata files to ensure consistency in the Node.js and Python ecosystems.

| File | Entity | Purpose |
| :--- | :--- | :--- |
| `package.json` | `"version": "4.1.0"` | Static asset versioning. [package.json:3]() |
| `setup.py` | `get_version()` | PyPI distribution versioning. [setup.py:27]() |
| `src/oscar/__init__.py` | `VERSION` | Runtime version identification. [src/oscar/__init__.py:2]() |

Sources: [package.json:1-5](), [setup.py:12-28](), [src/oscar/__init__.py:1-2]()

---

