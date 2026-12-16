<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [androguard/__init__.py](androguard/__init__.py)
- [androguard/core/resources/__init__.py](androguard/core/resources/__init__.py)
- [androguard/core/resources/public.py](androguard/core/resources/public.py)
- [androguard/core/resources/public.xml](androguard/core/resources/public.xml)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/data/APK/Annotation_classes.dex](tests/data/APK/Annotation_classes.dex)
- [tests/data/APK/FillArrays.dex](tests/data/APK/FillArrays.dex)
- [tests/data/APK/StringTests.dex](tests/data/APK/StringTests.dex)
- [tests/data/APK/Test.dex](tests/data/APK/Test.dex)

</details>



This page details how to install and set up Androguard, a comprehensive Python tool for analyzing Android applications. This document covers system requirements, installation methods, dependencies, and initial configuration to get you started with the tool.

## System Requirements

Androguard has the following basic requirements:

- **Python**: `>3.9.0`, excluding `3.9.1`, and `<4.0` [[pyproject.toml:13]]().
- **Operating Systems**: Linux, macOS, Windows [[setup.py:28-38]]().
- **Disk Space**: Sufficient space for analysis databases (via `dataset`) and APK files.

Sources: [[setup.py:27-38]](), [[pyproject.toml:13]]()

## Installation Methods

### Installation Using pip

The simplest way to install Androguard is via PyPI:

```bash
pip install androguard
```

Versions `>= 4.0.0` represent a significant update over the legacy `3.3.5` version, involving removals and refactoring of older components [[README.md:23-24]]().

Sources: [[README.md:17-24]]()

### Installation From Source (Development)

To install for development or to access the latest features:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/androguard/androguard.git
   cd androguard
   ```

2. **Install using Poetry**:
   Androguard uses Poetry for dependency management and packaging [[pyproject.toml:1-5]]().
   ```bash
   poetry install
   ```

3. **Install using pip (Editable)**:
   ```bash
   pip install -e .
   ```

Sources: [[setup.py:1-39]](), [[pyproject.toml:1-41]]()

## Dependencies and Package Structure

Androguard relies on a suite of libraries for static and dynamic analysis. These are defined in the build configuration files.

### Core Dependencies

| Dependency | Purpose | File Reference |
|------------|---------|----------------|
| `lxml` | XML processing for AXML/ARSC | [[pyproject.toml:15]]() |
| `networkx` | Graph analysis for Call Graphs | [[pyproject.toml:25]]() |
| `pydot` | Dot graph generation for CFGs | [[pyproject.toml:19]]() |
| `pygments` | Syntax highlighting in CLI output | [[pyproject.toml:14]]() |
| `asn1crypto` | Certificate and signature parsing | [[pyproject.toml:17]]() |
| `cryptography` | Advanced cryptographic operations | [[pyproject.toml:27]]() |
| `click` | CLI command routing | [[pyproject.toml:18]]() |
| `dataset` | SQLite abstraction for session persistence | [[pyproject.toml:22]]() |
| `apkInspector` | Low-level APK structure analysis | [[pyproject.toml:24]]() |

Sources: [[pyproject.toml:12-27]](), [[setup.py:5-6]]()

### Bundled Resource Data

Androguard bundles specific data files required for analysis, such as permission mappings and public resource IDs. These are defined in the `package_data` configuration:

- **API Specific Resources**: `aosp_permissions/*.json` and `api_permission_mappings/*.json` [[setup.py:17-20]]().
- **Core Resources**: `public.xml` for resource ID resolution [[setup.py:21]](). The `public.py` module loads these resources into the `SYSTEM_RESOURCES` dictionary at runtime [[androguard/core/resources/public.py:25-34]]().

For details, see [Package Structure and Resources](#2.1).

Sources: [[setup.py:16-22]](), [[pyproject.toml:29-34]](), [[androguard/core/resources/public.py:1-34]]()

## System Architecture: Installation to Code Entities

The following diagram maps the installation components to the actual code entities within the repository.

### Component Mapping
```mermaid
flowchart TD
    subgraph "Entry Points"
        E["androguard (CLI)"] --> |"points to"| F["androguard.cli.cli:entry_point"]
    end

    subgraph "Codebase (androguard/)"
        F --> G["cli/cli.py"]
        G --> H["core/resources/public.py"]
        G --> I["__init__.py"]
    end

    subgraph "Data Bundles (androguard/core/)"
        L["api_specific_resources/"]
        M["resources/public.xml"]
    end

    subgraph "External Dependencies"
        N["lxml"]
        O["networkx"]
        P["pygments"]
    end

    F -.-> N
    F -.-> P
    F -.-> O
    H -.-> M
```
Sources: [[setup.py:23-25]](), [[pyproject.toml:36-37]](), [[androguard/core/resources/public.py:8-9]]()

## CLI Entry Point and Initialization

When the `androguard` command is executed, it triggers the `entry_point` function in `androguard.cli.cli` [[setup.py:24]](), [[pyproject.toml:37]](). This function serves as the central dispatcher for all subcommands like `axml`, `arsc`, and `decompile`.

### Command Dispatch Flow
```mermaid
sequenceDiagram
    participant U as User
    participant C as cli:entry_point
    participant P as public.py
    participant R as public.xml

    U->>C: androguard [subcommand]
    C->>P: import SYSTEM_RESOURCES
    P->>R: open("public.xml")
    R-->>P: XML Data
    P-->>C: Loaded Resource Map
    C->>U: Execute Analysis
```
Sources: [[setup.py:23-25]](), [[androguard/core/resources/public.py:6-23]]()

## Environment Setup

### Virtual Environment (Recommended)
To avoid dependency conflicts, use a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
pip install androguard
```

### Verification
Verify the installation by checking the version, which is centrally defined in `androguard/__init__.py` [[androguard/__init__.py:4]]().
```bash
androguard --version
```

### CI/CD and Testing
Androguard uses GitHub Actions for automated testing and deployment. Local tests can be run using `unittest` discovery.
For details, see [CI/CD and GitHub Workflows](#2.2).

Sources: [[androguard/__init__.py:1-4]](), [[.github/workflows/tests.yml:31]]()

---

