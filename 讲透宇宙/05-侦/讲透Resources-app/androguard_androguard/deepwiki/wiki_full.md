# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [androguard/__init__.py](androguard/__init__.py)
- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_callgraph.py](tests/test_callgraph.py)

</details>



Androguard is a comprehensive Python framework for analyzing Android applications. It provides tools and libraries for static and dynamic analysis of APK, DEX, and ODEX files, enabling security researchers, app developers, and reverse engineers to examine Android apps for understanding their behavior, security vulnerabilities, or potentially malicious code.

Androguard is distributed as a Python package, supporting installation via `pip` or `Poetry`, and provides both a library for programmatic use and a suite of command-line tools.

Sources: [README.md:33-43](), [setup.py:8-15](), [androguard/__init__.py:4-4](), [pyproject.toml:1-8]()

## System Architecture

Androguard is organized into several major subsystems that work together to analyze Android applications. The core engine handles the parsing of binary formats, which are then consumed by the analysis engine to resolve cross-references and build higher-level abstractions.

### Code-to-Entity Mapping: Core Subsystems
The following diagram maps high-level analysis tasks to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Format Parsing (Natural Language Space)"
        APK_F["APK Analysis"]
        DEX_F["DEX/Bytecode Analysis"]
        AXML_F["Binary XML Analysis"]
        ARSC_F["Resource Table Analysis"]
    end

    subgraph "Implementation (Code Entity Space)"
        APK_C["androguard.core.apk.APK"]
        DEX_C["androguard.core.dex.DEX"]
        AXML_C["androguard.core.axml.AXMLPrinter"]
        ARSC_C["androguard.core.axml.ARSCParser"]
        
        APK_F --- APK_C
        DEX_F --- DEX_C
        AXML_F --- AXML_C
        ARSC_F --- ARSC_C
    end

    subgraph "Logic & Storage"
        Analysis["androguard.core.analysis.analysis.Analysis"]
        Session["androguard.session.Session"]
        DAD["androguard.decompiler.decompiler.DecompilerDAD"]
    end

    APK_C --> Analysis
    DEX_C --> Analysis
    Analysis --> Session
    DEX_C --> DAD
```

Sources: [androguard/cli/main.py:16-22](), [androguard/decompiler/decompiler.py:38-40](), [androguard/session.py:12-21](), [setup.py:12-12]()

## Analysis Workflow

The following diagram illustrates the typical workflow when analyzing an Android application with Androguard, from file identification to cross-reference (XREF) generation and call graph construction.

```mermaid
flowchart TD
    subgraph "Entry Points"
        MA["AnalyzeAPK() / AnalyzeDex()\n(androguard.misc)"]
        CLI["androguard cli\n(androguard.cli.cli:entry_point)"]
    end
    
    subgraph "File Identification"
        IA["is_android_raw()\n(androguard.core.androconf)"]
    end

    subgraph "Object Lifecycle"
        APK_O["APK Object"]
        DEX_O["DEX Object"]
        AN_O["Analysis Object"]
    end
    
    MA --> IA
    CLI --> IA
    
    IA -- "If APK" --> APK_O
    IA -- "If DEX" --> DEX_O
    
    APK_O -- "get_all_dex()" --> DEX_O
    DEX_O --> AN_O
    
    AN_O -- "create_xref()" --> XREF["XREF Resolution"]
    AN_O -- "get_call_graph()" --> CG["Call Graph (networkx)"]
```

Sources: [androguard/core/androconf.py:134-163](), [androguard/cli/cli.py:36-41](), [androguard/cli/main.py:110-123](), [tests/test_callgraph.py:30-35]()

## Core Components

### Configuration and Environment
Global settings, such as temporary directories, default API levels, and terminal color schemes, are managed by the `Configuration` singleton.
- `CONF`: A singleton instance of `Configuration` defined in `androguard.core.androconf`.
- `is_android_raw(raw)`: A utility to identify file types (APK, DEX, AXML, ARSC, DEY) based on magic numbers.

Sources: [androguard/core/androconf.py:49-116](), [androguard/core/androconf.py:134-163]()

### API-Specific Resources
Androguard includes bundled resources for mapping Android API calls to required permissions, which are critical for static analysis.
- `load_permissions(apilevel)`: Loads AOSP permission definitions from JSON files stored in `androguard.core.api_specific_resources`.
- `load_permission_mappings(apilevel)`: Loads the mapping between method signatures and permissions to identify which API calls trigger specific permission requirements.

Sources: [androguard/core/api_specific_resources/__init__.py:13-33](), [androguard/core/api_specific_resources/__init__.py:89-98](), [setup.py:16-22]()

### Decompilation
The **DAD** (DAD is A Decompiler) engine provides the ability to transform DEX bytecode back into human-readable Java or an Abstract Syntax Tree (AST).
- `DecompilerDAD`: A wrapper class that interfaces with `DvClass` and `DvMethod` to perform the decompilation process.
- `get_source_method(m)`: Generates Java source for a specific `MethodAnalysis` object.
- `get_ast_method(m)`: Generates a JSON-serializable AST for a method.
- `display_source(m)`: Prints syntax-highlighted Java source to the terminal using `pygments`.

Sources: [androguard/decompiler/decompiler.py:38-72]()

## System Requirements and Dependencies

Androguard requires **Python >= 3.9**. Key dependencies are managed via `pyproject.toml` and `requirements.txt`.

| Dependency | Purpose | Code Reference |
| :--- | :--- | :--- |
| `lxml` | Parsing and generating Android XML (AXML) | `pyproject.toml:15` |
| `networkx` | Constructing and analyzing Call Graphs | `pyproject.toml:25` |
| `dataset` | SQLite persistence for `Session` objects | `pyproject.toml:22` |
| `pygments` | Syntax highlighting for decompiled output | `androguard/decompiler/decompiler.py:30-33` |
| `apkInspector` | Advanced APK structure analysis | `pyproject.toml:24` |
| `cryptography` | Signature verification (v1, v2, v3) | `pyproject.toml:27` |
| `colorama` | Cross-platform terminal coloring | `androguard/core/androconf.py:19-23` |
| `click` | Command-line interface framework | `pyproject.toml:18` |

Sources: [pyproject.toml:12-27](), [setup.py:27-27](), [androguard/core/androconf.py:49-85](), [requirements.txt:1-14]()

## Command Line Interface
The CLI is the primary entry point for users, implemented using the `click` library. The main dispatcher is `androguard.cli.cli:entry_point`.

Available commands include:
- `axml`: Parse and decode binary XML files (e.g., `AndroidManifest.xml`).
- `arsc`: Decode resource tables (`resources.arsc`) and resolve resource IDs.
- `decompile`: Run the DAD decompiler or other supported third-party decompilers.
- `analyze`: Open an interactive IPython shell for ad-hoc analysis of Android files.
- `sign`: Extract and verify APK signature information.
- `cg`: Generate call graphs in various formats (GML, GEXF, GraphML).

Sources: [androguard/cli/cli.py:27-167](), [androguard/cli/main.py:26-64](), [setup.py:23-25](), [pyproject.toml:36-37]()

---

# Page: Installation and Setup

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

# Page: Package Structure and Resources

# Package Structure and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [androguard/__init__.py](androguard/__init__.py)
- [androguard/core/api_specific_resources/aosp_permissions/permissions_35.json](androguard/core/api_specific_resources/aosp_permissions/permissions_35.json)
- [androguard/core/api_specific_resources/aosp_permissions/permissions_36.json](androguard/core/api_specific_resources/aosp_permissions/permissions_36.json)
- [androguard/core/api_specific_resources/api_permission_mappings/permissions_16.json](androguard/core/api_specific_resources/api_permission_mappings/permissions_16.json)
- [androguard/core/api_specific_resources/api_permission_mappings/permissions_17.json](androguard/core/api_specific_resources/api_permission_mappings/permissions_17.json)
- [androguard/core/resources/__init__.py](androguard/core/resources/__init__.py)
- [androguard/core/resources/public.py](androguard/core/resources/public.py)
- [androguard/core/resources/public.xml](androguard/core/resources/public.xml)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page details the internal package layout of Androguard, the management of non-Python resources (such as AOSP permission mappings and resource IDs), the versioning strategy, and the dual build-system configuration.

## Internal Package Layout

Androguard is organized into several functional sub-packages. The core logic resides in `androguard.core`, while the command-line interface is handled by `androguard.cli`.

| Package Path | Purpose |
|--------------|---------|
| `androguard/core/` | Contains the primary parsers for APK, DEX, AXML, and ARSC formats. |
| `androguard/core/api_specific_resources/` | Bundles JSON data for Android permissions and API mappings [setup.py:17-20](). |
| `androguard/core/resources/` | Contains Android system resource definitions and `public.xml` [setup.py:21-22](). |
| `androguard/decompiler/` | Implementation of the DAD decompiler and its control flow analysis engine. |
| `androguard/cli/` | Click-based command dispatchers and specialized CLI tool implementations [setup.py:23-25](). |
| `androguard/pentest/` | Frida-based dynamic instrumentation modules and the Pentest interface. |

Sources: [setup.py:12-25](), [pyproject.toml:10]()

## Resource Bundling and Runtime Access

Androguard requires several non-Python data files to resolve Android-specific constants and permissions. These are bundled as `package_data` in both `setup.py` and `pyproject.toml` [setup.py:16-22](), [tool.setuptools.package_data]().

### AOSP Permissions and API Mappings
Permission data is stored in `androguard/core/api_specific_resources/`.
- **aosp_permissions/**: Contains JSON files (e.g., `permissions_35.json`) describing permission groups, labels, and icons extracted from AOSP [androguard/core/api_specific_resources/aosp_permissions/permissions_35.json:1-11]().
- **api_permission_mappings/**: Contains mappings between Android API method signatures and the permissions they require (e.g., `permissions_16.json`) [androguard/core/api_specific_resources/api_permission_mappings/permissions_16.json:1-7]().

### System Resource Resolution
The `public.xml` file, typically sourced from the Android SDK, is used to map resource IDs to their symbolic names [androguard/core/resources/public.xml:28-31](). 
The `androguard/core/resources/public.py` module parses this file at runtime to populate `SYSTEM_RESOURCES` [androguard/core/resources/public.py:8-34]().

### Resource Data Flow
```mermaid
flowchart TD
    subgraph "Filesystem (Resources)"
        PXML["public.xml"]
        APJSON["aosp_permissions/*.json"]
        AMJSON["api_permission_mappings/*.json"]
    end

    subgraph "Python Entity Space"
        PR["public.py"]
        SR["SYSTEM_RESOURCES (dict)"]
        APK["APK Class"]
    end

    PXML --> |"minidom.parseString"| PR
    PR --> |"populates"| SR
    SR --> |"used by"| APK
    APJSON -.-> |"runtime load"| APK
    AMJSON -.-> |"runtime load"| APK
```
Sources: [androguard/core/resources/public.py:8-34](), [setup.py:16-22](), [androguard/core/api_specific_resources/aosp_permissions/permissions_35.json:1-11]()

## Build System Configuration

Androguard maintains a dual build-system configuration to support both legacy `setuptools` environments and modern `Poetry` workflows.

### Setuptools (`setup.py`)
Used primarily for PyPI distribution and standard `pip` installs. It dynamically reads dependencies from `requirements.txt` [setup.py:5-6]() and defines the `androguard` console script entry point [setup.py:24]().

### Poetry (`pyproject.toml`)
The primary tool for dependency management and development. It defines strict Python version constraints (`>3.9.0,!=3.9.1,<4.0`) [pyproject.toml:13]() and manages the project metadata [pyproject.toml:1-8]().

### Version Synchronization
To ensure consistency across the CLI, library, and build metadata, the version is centrally defined in `androguard/__init__.py` as `__version__` [androguard/__init__.py:4]().
- `setup.py` imports this variable [setup.py:3]().
- `pyproject.toml` maintains a matching string for Poetry-based builds [pyproject.toml:5]().

Sources: [setup.py:3-26](), [pyproject.toml:1-41](), [androguard/__init__.py:1-4]()

## Component Relationship Diagram

This diagram associates high-level system components with their corresponding code entities and resource dependencies.

```mermaid
flowchart LR
    subgraph "Build & Metadata"
        V["androguard.__version__"]
        SP["setup.py"]
        PT["pyproject.toml"]
    end

    subgraph "Core Analysis Engine"
        AC["androguard.core"]
        RP["androguard.core.resources.public.py"]
        SR["SYSTEM_RESOURCES"]
    end

    subgraph "Data Assets"
        PX["public.xml"]
        PM["api_permission_mappings/"]
    end

    V --> SP
    V --> PT
    PX --> RP
    RP --> SR
    SR --> AC
    PM --> AC
```
Sources: [androguard/__init__.py:4](), [setup.py:3](), [androguard/core/resources/public.py:25-34](), [pyproject.toml:29-34]()

---

# Page: CI/CD and GitHub Workflows

# CI/CD and GitHub Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_mac_arm.yml](.github/workflows/tests_mac_arm.yml)
- [docs/README.md](docs/README.md)
- [tests/data/APK/Annotation_classes.dex](tests/data/APK/Annotation_classes.dex)
- [tests/data/APK/FillArrays.dex](tests/data/APK/FillArrays.dex)
- [tests/data/APK/StringTests.dex](tests/data/APK/StringTests.dex)
- [tests/data/APK/Test.dex](tests/data/APK/Test.dex)

</details>



This page describes the automated infrastructure used by Androguard for continuous integration, testing, and deployment. The repository utilizes GitHub Actions to ensure code quality across different platforms (Linux, macOS), automate the release process to PyPI, and maintain the documentation site.

## Automated Testing Workflows

Androguard employs two primary testing workflows to validate static analysis and decompilation logic against various Python versions and operating systems.

### Standard Test Suite (Linux)
The main test runner is defined in `tests.yml`. It triggers on every pull request to the `master` branch [tests.yml:4-6]().

**Execution Flow:**
1.  **Environment Setup**: Initializes an `ubuntu-latest` runner and installs Python 3.10 [tests.yml:11-20]().
2.  **Dependency Management**: Installs `poetry` and configures it to use the system environment instead of creating a virtual environment [tests.yml:23-25]().
3.  **Installation**: Executes `poetry install` to resolve all library dependencies [tests.yml:28]().
4.  **Test Execution**: Runs the `unittest` discovery module targeting the `tests` directory for all files matching `test_*.py` [tests.yml:31]().
5.  **Build Verification**: Runs `poetry build` to ensure the package can be successfully bundled into wheels and source distributions [tests.yml:35]().

### Mac ARM Testing
For hardware-specific validation (especially relevant for dependencies like Frida), the `tests_mac_arm.yml` workflow provides a manual trigger (`workflow_dispatch`) [tests_mac_arm.yml:4]().

**Implementation Details:**
-   **Runner**: Uses `macos-14` (Apple Silicon) [tests_mac_arm.yml:8]().
-   **Test Scope**: Specifically targets a subset of tests using the pattern `test_a*.py` via `unittest discover` [tests_mac_arm.yml:28]().

### Local Test Execution
Developers can replicate the CI environment locally using Poetry:
```bash
poetry install
poetry run python -m unittest discover -s tests -p 'test_*.py'
```

| Component | Description | Source |
| :--- | :--- | :--- |
| **Runner OS** | `ubuntu-latest` / `macos-14` | [tests.yml:11](), [tests_mac_arm.yml:8]() |
| **Python Version** | `3.10` | [tests.yml:20]() |
| **Test Discovery** | `python -m unittest discover` | [tests.yml:31]() |

**Sources:** [.github/workflows/tests.yml:1-35](), [.github/workflows/tests_mac_arm.yml:1-32]()

---

## PyPI Publishing Workflow

The `pythonpublish.yml` workflow automates the distribution of Androguard to the Python Package Index (PyPI). This is a manual process triggered via `workflow_dispatch` [pythonpublish.yml:4]().

### Publication Pipeline
The workflow follows a strict validation-before-upload sequence:
1.  **Validation**: It repeats the full test suite (`unittest discover`) to ensure no regressions are present in the release candidate [pythonpublish.yml:28]().
2.  **Packaging**: Generates distribution archives using `poetry build` [pythonpublish.yml:32]().
3.  **Upload**: Uses `twine` to upload the contents of the `dist/` directory [pythonpublish.yml:36-37]().
4.  **Security**: Authenticates using a PyPI API token stored in GitHub Secrets (`PYPI_API_TOKEN`) [pythonpublish.yml:40]().

**Sources:** [.github/workflows/pythonpublish.yml:1-40]()

---

## Documentation System

Androguard uses **MkDocs** to manage its technical documentation. The build and deployment process is automated via `build_documentation.yml`.

### Build Workflow
The `docs` job runs on `ubuntu-latest` and performs the following steps:
1.  **Python Setup**: Configures Python 3.10 and Poetry [build_documentation.yml:16-26]().
2.  **Doc Dependencies**: Navigates to the `docs/` directory and installs specialized requirements from `requirements.docs.txt` [build_documentation.yml:30-31]().
3.  **Deployment**: Executes `mkdocs gh-deploy --force`, which builds the static HTML and pushes it to the `gh-pages` branch of the repository [build_documentation.yml:32]().

### Local Documentation Development
As noted in `docs/README.md`, developers can preview changes locally or manage versions:
-   **Development Server**: `mkdocs serve` launches a local livereload server [docs/README.md:5]().
-   **Versioning**: The project supports `mike` for managing multiple versions of documentation (e.g., `latest` vs `v3.4.0`) [docs/README.md:19-20]().

**Sources:** [.github/workflows/build_documentation.yml:1-32](), [docs/README.md:1-20]()

---

## Workflow Integration Diagram

The following diagram illustrates how the GitHub Actions workflows interact with the codebase entities (Poetry, Unittest, Twine, MkDocs).

### CI/CD Data Flow
```mermaid
graph TD
    subgraph "GitHub Actions Runners"
        T_WS["tests.yml"]
        P_WS["pythonpublish.yml"]
        D_WS["build_documentation.yml"]
    end

    subgraph "Code Entities"
        PY_UT["unittest discover"]
        PTR_B["poetry build"]
        TW_U["twine upload"]
        MK_D["mkdocs gh-deploy"]
    end

    subgraph "External Destinations"
        PYPI["PyPI (dist/*.whl)"]
        GHP["GitHub Pages (HTML)"]
    end

    T_WS -->|"executes"| PY_UT
    T_WS -->|"validates"| PTR_B

    P_WS -->|"triggers"| PY_UT
    P_WS -->|"generates"| PTR_B
    PTR_B -->|"provides dist/"| TW_U
    TW_U -->|"uploads to"| PYPI

    D_WS -->|"installs"| REQ_DOCS["requirements.docs.txt"]
    D_WS -->|"invokes"| MK_D
    MK_D -->|"deploys to"| GHP
```
**Sources:** [.github/workflows/tests.yml:28-35](), [.github/workflows/pythonpublish.yml:31-37](), [.github/workflows/build_documentation.yml:28-32]()

### Dependency and Test Resolution
This diagram maps the natural language "Testing Process" to the specific CLI commands and files used in the workflows.

```mermaid
graph LR
    subgraph "Natural Language Process"
        DEP["Install Dependencies"]
        RUN["Run Unit Tests"]
        BLD["Build Package"]
    end

    subgraph "Code Entity Space"
        PI["poetry install"]
        UTD["python -m unittest discover -s tests"]
        PB["poetry build"]
    end

    DEP -.-> PI
    RUN -.-> UTD
    BLD -.-> PB

    PI --- W1[".github/workflows/tests.yml"]
    UTD --- W1
    PB --- W1
```
**Sources:** [.github/workflows/tests.yml:28-35](), [.github/workflows/tests_mac_arm.yml:25-32]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [androguard/misc.py](androguard/misc.py)
- [androguard/session.py](androguard/session.py)

</details>



This document describes the overall architecture of Androguard, detailing how its core components interact to enable Android application analysis. It covers the relationship between file parsers, the analysis engine, and the session management layer.

## Introduction

Androguard is a modular Python framework. Its architecture is centered around three primary layers: **Parsers** (which handle raw file formats), **Analysis** (which builds higher-level abstractions and cross-references), and **Session Management** (which provides persistence and coordinates multi-file analysis).

Sources: [androguard/core/androconf.py:119-163](), [androguard/session.py:13-23]()

## High-Level Architecture Overview

The following diagram illustrates how raw Android files are ingested into the system and transformed into interconnected analysis objects.

### System Entity Mapping
```mermaid
graph TD
    subgraph "Input Space (Files)"
        F_APK["APK File"]
        F_DEX["DEX File"]
    end

    subgraph "Code Entity Space (Parsers)"
        C_APK["class APK (androguard.core.apk)"]
        C_DEX["class DEX (androguard.core.dex)"]
        C_ARSC["class ARSCParser (androguard.core.axml)"]
    end

    subgraph "Logic Space (Analysis Engine)"
        C_ANA["class Analysis (androguard.core.analysis.analysis.Analysis)"]
        C_XREF["create_xref()"]
    end

    subgraph "Persistence Space"
        C_SES["class Session (androguard.session.Session)"]
        DB[("dataset.connect('sqlite:///...')")]
    end

    F_APK --> C_APK
    F_DEX --> C_DEX
    
    C_APK --> C_ARSC
    C_APK --> C_DEX
    
    C_DEX --> C_ANA
    C_ANA --> C_XREF
    
    C_ANA --> C_SES
    C_SES --> DB
```
Sources: [androguard/session.py:127-164](), [androguard/misc.py:31-80](), [androguard/core/androconf.py:119-163]()

## Core Components

### 1. File Parsers
Androguard uses specialized classes to map binary Android formats into Python objects. The `is_android_raw` function acts as a dispatcher to identify these formats based on magic bytes.

*   **APK Parser**: Handled by the `APK` class. It manages the ZIP container, extracts `AndroidManifest.xml`, and iterates through all `classes.dex` files.
*   **DEX Parser**: Handled by the `DEX` class. It parses the Dalvik Executable format, including string IDs, type IDs, and method definitions.
*   **AXML/ARSC Parsers**: Handle binary XML and resource tables respectively, allowing resolution of resource IDs to actual values.

Sources: [androguard/core/androconf.py:134-163](), [androguard/session.py:147-158](), [androguard/misc.py:72-76]()

### 2. Analysis Engine
While parsers provide raw data, the `Analysis` object (often referred to as `vmx` or `dx` in the codebase) provides the semantic layer.

*   **`Analysis`**: The central coordinator for cross-references (XREFs). For details, see [Core Components](#3.1).
*   **Cross-References**: Resolved via `Analysis.create_xref()`. This links method calls (`XREF_TO`/`XREF_FROM`) and field accesses across multiple DEX files.
*   **Decompiler Integration**: The `Analysis` object is typically associated with a decompiler (e.g., `DecompilerDAD`) to provide source-level views of the bytecode.

Sources: [androguard/core/analysis/analysis.py:369-445](), [androguard/session.py:211-214](), [androguard/decompiler/decompiler.py:38-52]()

### 3. Session Management
The `Session` class is the top-level container for an analysis project. It manages the lifecycle of multiple APK and DEX files, ensuring that references between them (like a library DEX and an app DEX) are correctly resolved.

*   **Persistence**: Uses the `dataset` library to store analysis metadata in a SQLite database.
*   **Coordination**: The `addAPK` and `addDEX` methods ensure that new files are added to the correct `Analysis` context and that XREFs are updated.

For details, see [Session Management](#3.2).

Sources: [androguard/session.py:13-50](), [androguard/session.py:127-164]()

## Analysis Lifecycle

The typical flow of data from a file to a fully resolved analysis object follows a strict sequence, often triggered by convenience functions in `androguard.misc`.

### Code Execution Flow
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant M as androguard.misc.AnalyzeAPK
    participant S as androguard.session.Session
    participant A as androguard.core.analysis.analysis.Analysis
    participant D as androguard.decompiler.decompiler.DecompilerDAD

    U->>M: Call AnalyzeAPK(file)
    M->>S: get_default_session()
    S->>S: addAPK(filename, data)
    S->>A: Create Analysis instance
    loop For each DEX in APK
        S->>A: dx.add(DEX_Object)
        S->>D: Set DecompilerDAD(DEX, dx)
    end
    S->>A: dx.create_xref()
    A->>A: Resolve Method/Field/String XREFs
    S->>U: Return (APK, [DEX], Analysis)
```
Sources: [androguard/misc.py:31-80](), [androguard/session.py:127-164](), [androguard/session.py:211-214]()

## Global Configuration System

Androguard maintains a global configuration singleton `CONF` defined in `androconf.py`. This system manages environment-wide settings that affect all components.

| Key | Description | Default / Source |
| :--- | :--- | :--- |
| `TMP_DIRECTORY` | Path for temporary file storage | `tempfile.gettempdir()` [androguard/core/androconf.py:55]() |
| `DEFAULT_API` | Fallback API level for resource resolution | `16` [androguard/core/androconf.py:59]() |
| `SESSION` | The active global `Session` object | `None` [androguard/core/androconf.py:61]() |
| `COLORS` | Colorama-based terminal output themes | `Fore.YELLOW`, etc. [androguard/core/androconf.py:63-85]() |

Sources: [androguard/core/androconf.py:49-86](), [androguard/core/androconf.py:89-116](), [androguard/misc.py:19-28]()

## Summary of Major Classes

| Class | Location | Role |
| :--- | :--- | :--- |
| `Session` | [androguard/session.py:13]() | Top-level container; manages persistence and multiple files. |
| `Analysis` | [androguard/core/analysis/analysis.py:369]() | High-level analysis engine; calculates XREFs and call graphs. |
| `APK` | `androguard/core/apk/__init__.py` | Parser for the APK container and manifest. |
| `DEX` | `androguard/core/dex/__init__.py` | Parser for Dalvik Executable bytecode. |
| `DecompilerDAD` | [androguard/decompiler/decompiler.py:38]() | Interface between the analysis engine and the DAD decompiler. |

Sources: [androguard/session.py:13](), [androguard/decompiler/decompiler.py:38](), [androguard/misc.py:31-80]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [tests/test_analysis.py](tests/test_analysis.py)
- [tests/test_dex.py](tests/test_dex.py)

</details>



This page details the main analysis components of Androguard: `Analysis`, `ClassAnalysis`, `MethodAnalysis`, `FieldAnalysis`, and `StringAnalysis`. These components wrap the raw DEX objects to provide higher-level abstractions, cross-references (XREFs), and control flow information.

## Overview

The analysis engine transforms raw DEX structures into a searchable, interconnected graph. While the `DEX` class provides a literal representation of the file format, the `Analysis` suite provides the relational intelligence.

### Analysis Entity Mapping

This diagram maps the natural language concepts of Android analysis to their specific code entities in Androguard.

```mermaid
graph LR
    subgraph "Natural Language Space"
        API["Android API Reference"]
        Code["Bytecode Logic"]
        Data["Static Strings"]
        Flow["Control Flow"]
    end

    subgraph "Code Entity Space"
        API --> ExtCls["ClassAnalysis (is_external=True)"]
        Code --> MAnalysis["MethodAnalysis"]
        Data --> SAnalysis["StringAnalysis"]
        Flow --> BBlocks["BasicBlocks / DEXBasicBlock"]
    end

    MAnalysis --> |"wraps"| EncodedMethod["EncodedMethod"]
    ExtCls --> |"stub for"| MethodIdItem["MethodIdItem"]
    BBlocks --> |"contains"| Instruction["Instruction"]
```

Sources: [androguard/core/analysis/analysis.py:371-390](), [androguard/core/analysis/analysis.py:114-179](), [androguard/core/analysis/analysis.py:813-820](), [androguard/core/analysis/analysis.py:1187-1195]()

## The Analysis Class

The `Analysis` class is the central container for the entire analysis state. It coordinates the creation of cross-references across one or more DEX files, effectively supporting multi-DEX applications.

Key responsibilities include:
- **DEX Registration**: Adding `DEX` objects via `add(vm)` [androguard/core/analysis/analysis.py:421-440]().
- **XREF Creation**: Running `create_xref()` to populate the relationship graph between classes, methods, fields, and strings [androguard/core/analysis/analysis.py:534-540]().
- **Object Retrieval**: Providing global lookup for classes (`get_class_analysis`), methods (`get_method_analysis`), and strings [androguard/core/analysis/analysis.py:734-800]().

Sources: [androguard/core/analysis/analysis.py:371-410](), [androguard/core/analysis/analysis.py:534-600](), [androguard/core/analysis/analysis.py:734-745]()

## ClassAnalysis

`ClassAnalysis` wraps a `ClassDefItem` (for internal classes) or acts as a placeholder for external classes (API references).

| Feature | Description |
|---|---|
| **Internal Class** | Wraps a `ClassDefItem` found within the analyzed DEX files. Accessible via `get_vm_class()` [androguard/core/analysis/analysis.py:1178-1185](). |
| **External Class** | A stub representing a class referenced by the code but not defined in the DEX (e.g., `Landroid/app/Activity;`). `is_external()` returns `True` [androguard/core/analysis/analysis.py:1187-1195](). |
| **XREF_TO** | Classes that this class references, such as those it extends, implements, or uses in its bytecode [androguard/core/analysis/analysis.py:1330-1340](). |
| **XREF_FROM** | Other classes that reference this class [androguard/core/analysis/analysis.py:1342-1350](). |

Sources: [androguard/core/analysis/analysis.py:1150-1200](), [androguard/core/analysis/analysis.py:1330-1360](), [tests/test_analysis.py:59-62]()

## MethodAnalysis

`MethodAnalysis` is responsible for the behavioral analysis of a single method. It bridges the gap between raw bytecode and the Control Flow Graph (CFG).

### Method Data Flow

```mermaid
graph TD
    EM["EncodedMethod (DEX)"] --> MA["MethodAnalysis"]
    MA --> BB["BasicBlocks Collection"]
    BB --> B1["DEXBasicBlock 1"]
    BB --> B2["DEXBasicBlock 2"]
    
    MA --> XTo["XREF_TO (Calls out)"]
    MA --> XFrom["XREF_FROM (Called by)"]
    
    B1 --> |"Control Flow"| B2
    B1 --> |"Instructions"| Ins["Instruction List"]
```

- **External Methods**: Represented when a method is invoked (via `invoke-*` opcodes) but its implementation is not in the analyzed DEX [androguard/core/analysis/analysis.py:1820-1835]().
- **Basic Blocks**: Calculated by identifying jump targets (branching opcodes) and leaders [androguard/core/analysis/analysis.py:180-200]().
- **Permissions**: Maps API calls within the method to required Android permissions using internal resource mappings [androguard/core/analysis/analysis.py:2020-2040]().

Sources: [androguard/core/analysis/analysis.py:1640-1700](), [androguard/core/analysis/analysis.py:180-215](), [androguard/core/bytecode.py:154-170](), [androguard/core/analysis/analysis.py:30-49]()

## FieldAnalysis and StringAnalysis

These components track the lifecycle of data within the application.

- **FieldAnalysis**: Tracks `XREF_READ` and `XREF_WRITE` operations. It identifies which methods access or modify specific class fields [androguard/core/analysis/analysis.py:907-920]().
- **StringAnalysis**: Maps every unique string in the DEX to the methods that reference it. This is critical for finding URLs, hardcoded keys, or hidden commands [androguard/core/analysis/analysis.py:813-830]().

Sources: [androguard/core/analysis/analysis.py:813-904](), [androguard/core/analysis/analysis.py:907-1015]()

## External Stubs (API References)

Androguard handles Android Framework calls (e.g., `Ljava/net/URL;->openConnection`) by creating "External" stubs during the cross-reference phase.

1. During `create_xref()`, Androguard checks if a `MethodIdItem` or `TypeIdItem` has a corresponding `EncodedMethod` or `ClassDefItem` in the registered DEX files [androguard/core/analysis/analysis.py:534-550]().
2. If not found, it instantiates a `ClassAnalysis` or `MethodAnalysis` with `is_external=True` [androguard/core/analysis/analysis.py:1187-1195]().
3. These stubs allow XREFs to be tracked even for code that isn't present, enabling analysis like "find all calls to `Runtime.exec()`" [androguard/core/analysis/analysis.py:1820-1835]().

Sources: [androguard/core/analysis/analysis.py:1187-1195](), [androguard/core/analysis/analysis.py:1820-1835](), [tests/test_analysis.py:189-199]()

## Control Flow Components

Control flow is modeled using `BasicBlocks` and `DEXBasicBlock`.

- **BasicBlocks**: A collection of all blocks in a method, providing utility functions to find blocks by instruction address (`get_basic_block`) [androguard/core/analysis/analysis.py:113-148]().
- **DEXBasicBlock**: Represents a maximal sequence of instructions with one entry and one exit point. It stores `childs` (successors) and `fathers` (predecessors) to form the CFG [androguard/core/analysis/analysis.py:179-210]().
- **ExceptionAnalysis**: Links blocks to their respective `try-catch` handlers by parsing the `encoded_exception_handler` structures [androguard/core/analysis/analysis.py:51-60]().

Sources: [androguard/core/analysis/analysis.py:51-80](), [androguard/core/analysis/analysis.py:113-210](), [androguard/core/bytecode.py:169-180]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/misc.py](androguard/misc.py)
- [androguard/session.py](androguard/session.py)
- [tests/test_misc.py](tests/test_misc.py)

</details>



This page describes how Androguard manages analysis sessions, which allow for persistent storage and retrieval of analyzed Android applications and their components. Session management is a key feature for analysis workflows, enabling users to save their work and continue analysis later without having to reprocess files.

For information about core components of the Androguard analysis engine, see [Core Components](3.1).

## Overview of Session Management

The session management system in Androguard provides a way to store and retrieve analyzed APK, DEX, and ODEX files. It serves as a container for all the analysis objects and their relationships, allowing for efficient retrieval of previously analyzed data. Sessions can be stored in a SQLite database for persistence via the `dataset` library.

**Key capabilities of the Session management system:**

1. Storing and retrieving analyzed APK, DEX, and ODEX files.
2. Tracking cross-references between classes, methods, and fields across multiple DEX files.
3. Persistence of analysis results and event logs to an SQLite database.
4. Coordination of multi-DEX analysis within a single `Analysis` object.

### Code to Entity Mapping: High-Level API
The following diagram maps high-level analysis functions to the internal `Session` management entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Script / CLI"]
        Persist["Persistent Storage"]
    end

    subgraph "Code Entity Space"
        AnalyzeAPK["misc.AnalyzeAPK()"]
        AnalyzeDex["misc.AnalyzeDex()"]
        GetSession["misc.get_default_session()"]
        SessionClass["session.Session"]
        SQLite[("androguard.db (SQLite)")]
        Dataset["dataset.connect()"]
    end

    User --> AnalyzeAPK
    User --> AnalyzeDex
    AnalyzeAPK --> GetSession
    GetSession --> SessionClass
    SessionClass --> Dataset
    Dataset --> SQLite
```
Sources: [androguard/session.py:13-24](), [androguard/misc.py:19-28](), [androguard/misc.py:31-49](), [androguard/misc.py:83-94]()

## Session Class Architecture

The `Session` class is the central component. It manages internal dictionaries for mapping digests to objects and interacts with the database for event logging.

```mermaid
classDiagram
    class Session {
        +analyzed_files: defaultdict
        +analyzed_digest: dict
        +analyzed_apk: dict
        +analyzed_dex: dict
        +analyzed_vms: OrderedDict
        +db: dataset.Database
        +table_information: Table
        +table_session: Table
        +__init__(export_ipython, db_url)
        +addAPK(filename, data) tuple
        +addDEX(filename, data, dx, postpone_xref) tuple
        +add(filename, raw_data, dx) str
        +save(filename) None
        +reset() None
    }
    
    class Analysis {
        +add(vm) None
        +create_xref() None
    }
    
    class APK {
        +get_all_dex() list
    }
    
    class DEX {
        +set_decompiler(decompiler)
    }
    
    Session --> Analysis: manages
    Session --> APK: manages
    Session --> DEX: manages
```
Sources: [androguard/session.py:13-73](), [androguard/session.py:127-165](), [androguard/session.py:166-221]()

## Session Initialization and Configuration

### Creating a Session
A session is initialized by connecting to a database (defaulting to `sqlite:///androguard.db`) and setting up tracking tables [androguard/session.py:25-49]().

```python
from androguard.session import Session

# Create a session with default settings
session = Session()

# Create a session with custom database URL
session = Session(db_url='sqlite:///my_analysis.db')
```
Sources: [androguard/session.py:25-49]()

### Default Session Configuration
The `androconf.CONF` object holds a global reference to a session. The function `get_default_session()` ensures a singleton-like access to this global state [androguard/misc.py:19-28]().

```python
# Get the default session from global config
from androguard.misc import get_default_session
session = get_default_session()
```
Sources: [androguard/misc.py:19-28]()

## Session Database Structure

The `Session` class uses the `dataset` library to manage an SQLite backend. It creates four primary tables:

| Table Name | Purpose |
|------------|---------|
| `information` | Stores file metadata: `filename`, `digest`, and `type` (APK/DEX). |
| `session` | Stores a unique `session_id` for the current run. |
| `pentest` | Stores dynamic analysis events (calls, params, returns). |
| `system` | Stores system-level events and information. |

Sources: [androguard/session.py:39-48](), [androguard/session.py:105-125]()

## Adding and Analyzing Files

### The add() Lifecycle
The `add()` method acts as a dispatcher. It uses `androconf.is_android_raw()` to determine the file type and routes the data to `addAPK` or `addDEX` [androguard/session.py:272-313]().

```mermaid
flowchart TD
    A["session.add(filename, data)"] --> B{"androconf.is_android_raw()"}
    B -- "APK" --> C["addAPK()"]
    B -- "DEX" --> D["addDEX()"]
    
    C --> C1["Create apk.APK object"]
    C1 --> C2["Iterate get_all_dex()"]
    C2 --> D
    
    D --> D1["Create dex.DEX object"]
    D1 --> D2["dx.add(DEX)"]
    D2 --> D3["dx.create_xref()"]
    D3 --> D4["DEX.set_decompiler(DecompilerDAD)"]
```
Sources: [androguard/session.py:127-165](), [androguard/session.py:166-221](), [androguard/session.py:272-313]()

### Multi-DEX Coordination
When an APK is added, the `Session` ensures that all extracted DEX files are added to the **same** `Analysis` (vmx) object.
1. `addAPK` creates a new `Analysis` object `dx` [androguard/session.py:153-154]().
2. It calls `addDEX` for every DEX file found in the APK, passing the same `dx` reference [androguard/session.py:156-158]().
3. `addDEX` appends the DEX to the `Analysis` object via `dx.add(d)` [androguard/session.py:206-206]().
4. Cross-references are calculated across the entire set of DEX files via `dx.create_xref()` [androguard/session.py:161-161]().

## Convenience Functions

Androguard provides two main entry points in `androguard.misc` for quick analysis.

### AnalyzeAPK
`AnalyzeAPK` handles the full pipeline: APK parsing, DEX extraction, and cross-reference generation. If no session is provided, it performs a one-off analysis [androguard/misc.py:31-80]().
Sources: [androguard/misc.py:31-80]()

### AnalyzeDex
`AnalyzeDex` focuses on a single DEX file. It defaults to using the session returned by `get_default_session()` if none is provided [androguard/misc.py:83-106]().
Sources: [androguard/misc.py:83-106]()

## Persistence and Retrieval

### Saving the Session
The `save()` method commits all pending database transactions [androguard/session.py:51-56]().
```python
session.save()
```
Sources: [androguard/session.py:51-56]()

### Retrieving Objects
Objects can be retrieved using their SHA256 digest or the filename used during ingestion.
- `get_objects_apk(filename, digest)`: Returns a tuple of `(APK, [DEX], Analysis)` [androguard/session.py:427-452]().
- `get_objects_dex()`: An iterator yielding `(digest, DEX, Analysis)` for all registered DEX files [androguard/session.py:453-474]().

## Decompiler Integration
During the `addDEX` process, the `Session` automatically attaches a decompiler to the DEX object. By default, it uses `DecompilerDAD` [androguard/session.py:211-214]().
```python
for d in dx.vms:
    d.set_decompiler(DecompilerDAD(d, dx))
    d.set_analysis(dx)
```
Sources: [androguard/session.py:211-214]()

## Related Pages
- [Core Architecture](3) - High-level overview of object relationships.
- [Core Components](3.1) - Details on `Analysis`, `ClassAnalysis`, and `MethodAnalysis`.
- [Static Analysis](5) - How the data processed here is used for deeper inspection.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/misc.py](androguard/misc.py)
- [androguard/session.py](androguard/session.py)
- [requirements.txt](requirements.txt)
- [tests/test_callgraph.py](tests/test_callgraph.py)

</details>



This page documents the command-line interface (CLI) tools provided by Androguard, explaining their purpose, implementation, and usage. The Androguard CLI provides a comprehensive set of tools for Android application analysis from the command line, covering static analysis, decompilation, signature verification, and dynamic analysis capabilities.

## Overview

The Androguard CLI is built using the `click` library [requirements.txt:5-5](), providing a unified entry point for various analysis tasks. The main entry point is defined in `androguard/cli/cli.py`, which uses a command group to dispatch to specific subcommands [androguard/cli/cli.py:27-36]().

### Global Configuration and Logging
The CLI entry point initializes global logging via `loguru` [androguard/cli/cli.py:41-41]() and manages verbosity levels [androguard/cli/cli.py:37-40](). Global configuration settings, such as temporary directories and color output for the terminal, are managed by the `Configuration` singleton in `androconf.py`.

### CLI Component Architecture

The following diagram maps the CLI commands to their respective implementation functions and core classes.

**CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entry Point (androguard/cli/cli.py)"
        EP["entry_point()"]
    end

    subgraph "Subcommand Dispatchers (androguard/cli/cli.py)"
        EP --> axml_cmd["axml()"]
        EP --> arsc_cmd["arsc()"]
        EP --> dec_cmd["decompile()"]
        EP --> analyze_cmd["analyze()"]
    end

    subgraph "Main Logic (androguard/cli/main.py)"
        axml_cmd --> axml_main["androaxml_main()"]
        arsc_cmd --> arsc_main["androarsc_main()"]
        dec_cmd --> export_apps["export_apps_to_format()"]
        analyze_cmd --> analyze_main["androlyze_main()"]
    end

    subgraph "Core Classes (Code Entity Space)"
        axml_main --> AXMLPrinter["AXMLPrinter (androguard/core/axml.py)"]
        arsc_main --> ARSCParser["ARSCParser (androguard/core/axml.py)"]
        export_apps --> DecompilerDAD["DecompilerDAD (androguard/decompiler/decompiler.py)"]
        analyze_main --> Session["Session (androguard/session.py)"]
    end
```
Sources: [androguard/cli/cli.py:27-156](), [androguard/cli/main.py:26-125](), [androguard/session.py:13-29]()

## Static Analysis Commands

Static analysis subcommands allow for rapid inspection of Android binary formats without entering an interactive environment. For details, see [Static Analysis Commands](#4.1).

### `axml` - Binary XML Parser
Decodes Android binary XML files (AXML). It can extract `AndroidManifest.xml` directly from an APK or process standalone `.xml` files [androguard/cli/main.py:30-48]().
*   **Implementation**: Uses `AXMLPrinter` to convert binary chunks into an `lxml` object [androguard/cli/main.py:43-47]().
*   **Output**: Supports syntax-highlighted terminal output using `pygments` [androguard/cli/main.py:58-63]().

### `arsc` - Resource Table Parser
Decodes `resources.arsc` files to resolve resource IDs, list packages, or extract specific locales/types [androguard/cli/cli.py:156-167]().
*   **Resource Resolution**: The `--id` option uses `ARSCParser.get_resource_xml_name` and `get_resolved_res_configs` to map hex IDs to their string values and configurations [androguard/cli/cli.py:224-234]().
*   **Data Flow**: Identifies file type (APK or ARSC) via `androconf.is_android()` [androguard/cli/cli.py:193-194]() and instantiates `ARSCParser` [androguard/cli/cli.py:202-202]().

### `decompile` - Code Export
Batch decompiles APK classes and methods into a specified directory structure [androguard/cli/main.py:110-118]().
*   **Decompiler Selection**: Supports multiple backends including the internal `DecompilerDAD`, `dex2jad`, and `fernflower` [androguard/cli/main.py:157-192]().
*   **Filtering**: Allows regex-based filtering of methods to dump via the `--limit` option.

Sources: [androguard/cli/cli.py:44-247](), [androguard/cli/main.py:26-204](), [androguard/core/axml.py:19-19]()

## Interactive Analysis (`analyze`)

The `analyze` command provides an ad-hoc analysis environment by dropping the user into an interactive IPython shell [androguard/cli/cli.py:429-447]().

### Session Integration
The CLI uses the `Session` class to maintain state across multiple files and support persistence [androguard/session.py:13-23](). When a file is loaded, the environment automatically populates variables for the `APK`, `DEX`, and `Analysis` objects [androguard/session.py:127-164]().

**Data Flow: Interactive Session Initialization**
```mermaid
sequenceDiagram
    participant U as User
    participant CLI as cli.py:analyze()
    participant M as main.py:androlyze_main()
    participant S as Session
    participant IP as IPython Shell

    U->>CLI: androguard analyze app.apk
    CLI->>M: androlyze_main(input_file)
    M->>S: s = Session()
    M->>S: s.addAPK(input_file)
    S->>S: dx = Analysis()
    S->>S: dx.create_xref()
    M->>IP: start_ipython(user_ns={'a': apk, 'd': dex, 'dx': dx})
    IP-->>U: Interactive Prompt
```
Sources: [androguard/session.py:13-50](), [androguard/session.py:127-164](), [androguard/misc.py:31-80]()

## Call Graph Generation (`cg`)

The `cg` command generates method-level call graphs using `networkx` [androguard/cli/cli.py:9-9]().

### Features
*   **Filtering**: Can filter nodes by class name, method name, or descriptor using regex [tests/test_callgraph.py:53-83]().
*   **Node Types**: Distinguishes between internal methods and `ExternalMethod` stubs [tests/test_callgraph.py:4-4](), [tests/test_callgraph.py:20-24]().
*   **Formats**: Exports to GML, GEXF, GraphML, and Pajek.

Sources: [tests/test_callgraph.py:16-51](), [androguard/cli/main.py:120-120]()

## Dynamic Analysis and Disassembly

Dynamic commands interface with Frida for live instrumentation. For details, see [Dynamic Analysis Commands](#4.2).

### `trace` and `dtrace`
Provides Frida-based instrumentation. `trace` pushes and starts an APK, while `dtrace` attaches to an existing package.
*   **Pentest Integration**: Uses the `DynamicUI` class to manage terminal interaction during a tracing session [androguard/cli/main.py:22-22]().

### `disassemble`
Displays Dalvik bytecode instructions.
*   **Implementation**: Utilizes `get_bytecodes_method` to fetch raw instruction streams for specific methods [androguard/cli/main.py:20-20]().

### `sign`
Verifies APK signatures (v1, v2, v3) and extracts certificate fingerprints. It uses `calculate_fingerprint` for MD5/SHA hashes [androguard/util.py:23-23]().

Sources: [androguard/cli/cli.py:22-22](), [androguard/cli/main.py:20-23](), [androguard/util.py:23-23]()

---

# Page: Static Analysis Commands

# Static Analysis Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [requirements.txt](requirements.txt)
- [tests/test_callgraph.py](tests/test_callgraph.py)
- [tests/test_cli_decompile.py](tests/test_cli_decompile.py)

</details>



This page provides a technical deep-dive into the static analysis subcommands of the Androguard CLI. These tools facilitate the inspection of Android binaries (APK, DEX, AXML, ARSC) without execution, leveraging the core engine to parse structures, resolve resources, and generate call graphs.

## Overview

The Androguard CLI is built on the `click` library [requirements.txt:5-5](). The central entry point is defined in `androguard/cli/cli.py` [androguard/cli/cli.py:27-36](), which dispatches commands to implementation functions located primarily in `androguard/cli/main.py`.

### Static Analysis Command Pipeline

The following diagram illustrates the flow from a CLI command to the core engine components and the export pipeline.

**Static Analysis Command Flow**
```mermaid
graph TD
    subgraph "CLI Layer (androguard/cli/cli.py)"
        axml_cmd["axml()"]
        arsc_cmd["arsc()"]
        cg_cmd["cg()"]
        dec_cmd["decompile()"]
        dis_cmd["disassemble()"]
    end

    subgraph "Main Logic (androguard/cli/main.py)"
        axml_main["androaxml_main()"]
        arsc_main["androarsc_main()"]
        cg_main["androcg_main()"]
        export_apps["export_apps_to_format()"]
        dis_main["androdis_main()"]
    end

    subgraph "Core Engine (Code Entity Space)"
        AXMLPrinter["AXMLPrinter (androguard/core/axml.py)"]
        ARSCParser["ARSCParser (androguard/core/axml.py)"]
        Analysis["Analysis (androguard/core/analysis/analysis.py)"]
        DecompilerDAD["DecompilerDAD (androguard/decompiler/decompiler.py)"]
        DEX["DEX (androguard/core/dex.py)"]
    end

    axml_cmd --> axml_main --> AXMLPrinter
    arsc_cmd --> arsc_main --> ARSCParser
    cg_cmd --> cg_main --> Analysis
    dec_cmd --> export_apps --> DecompilerDAD
    dis_cmd --> dis_main --> DEX
```
Sources: [androguard/cli/cli.py:44-729](), [androguard/cli/main.py:26-260](), [androguard/decompiler/decompiler.py:38-39]()

---

## Subcommand Details

### axml (Binary XML Parsing)
The `axml` command decodes Android Binary XML files. It can operate on a standalone file or extract a specific resource (defaulting to `AndroidManifest.xml`) from an APK [androguard/cli/cli.py:67-96]().

*   **Logic**: It uses `androconf.is_android()` to determine if the input is an APK or a raw AXML file [androguard/cli/main.py:30-31]().
*   **Engine Call**: Invokes `AXMLPrinter` to retrieve an `lxml` object [androguard/cli/main.py:43-47]().
*   **Output**: The resulting XML is either written to a file or pretty-printed to `stdout` with syntax highlighting via `pygments` [androguard/cli/main.py:52-63]().

### arsc (Resource Table Analysis)
The `arsc` command parses `resources.arsc` files to resolve resource IDs and inspect configurations [androguard/cli/cli.py:156-209]().

*   **Resource Resolution**: Using the `--id` flag, the tool calls `ARSCParser.get_resource_xml_name()` and `ARSCParser.get_resolved_res_configs()` to map a hex ID (e.g., `0x7f040001`) to its name and value across different locales [androguard/cli/cli.py:224-234]().
*   **Implementation**: It identifies the file type and instantiates `ARSCParser` [androguard/cli/cli.py:193-202](). The `androarsc_main` function handles the XML serialization of the requested resource type (e.g., `public`, `string`) [androguard/cli/main.py:66-91]().

### sign (Signature Verification)
The `sign` command verifies the integrity and authenticity of an APK.
*   **Verification**: It checks for v1 (JAR signing), v2, v3, and v3.1 signature schemes [androguard/cli/main.py:375-507]().
*   **Fingerprinting**: Uses `calculate_fingerprint` from `androguard.util` to generate MD5, SHA1, and SHA256 hashes of the certificates [androguard/util.py:23-23]().

### disassemble (Bytecode Inspection)
The `disassemble` command provides a human-readable view of Dalvik bytecode instructions.
*   **Logic**: It utilizes `get_bytecodes_method` to fetch the raw instruction stream for a given method [androguard/cli/main.py:20-20]().
*   **Formatting**: The output includes offsets, instruction names, and registers, often colorized based on `androconf.CONF["COLORS"]` [androguard/core/androconf.py:63-85]().

---

## The Export Pipeline: `export_apps_to_format`

The `decompile` CLI command triggers `export_apps_to_format`, a robust pipeline for batch processing and exporting analysis results [androguard/cli/main.py:110-118]().

| Feature | Implementation / Logic |
| :--- | :--- |
| **Backend Support** | Supports `DecompilerDAD` (internal), `dex2jad`, `dex2fernflower`, and `ded` [androguard/cli/main.py:157-192](). |
| **Directory Management** | Creates a structured output directory. Includes a safety check to clean existing directories using `androconf.rrmdir` [androguard/cli/main.py:126-147](). |
| **Filtering** | Uses `re.compile` on the `--limit` argument to filter which methods are processed based on class name or signature [androguard/cli/main.py:149-150](). |
| **Jar Export** | Can optionally bundle decompiled classes into a `.jar` file using `Dex2Jar` [androguard/cli/main.py:196-204](). |

Sources: [androguard/cli/main.py:110-260](), [androguard/decompiler/decompiler.py:38-39]()

---

## Call Graph Generation (`cg`)

The `cg` command generates a Method Call Graph (MCG) for the entire application or specific subsets [androguard/cli/cli.py:589-603]().

### Data Flow and Implementation
1.  **Analysis Initialization**: The command loads the APK/DEX into an `Analysis` object [androguard/cli/cli.py:623-640]().
2.  **Graph Construction**: It calls `dx.get_call_graph()`, which uses `networkx` to build a directed graph [androguard/cli/cli.py:9-9](), [tests/test_callgraph.py:30-30]().
3.  **Filtering**: Nodes can be filtered by `classname`, `methodname`, or `descriptor` regex patterns during the `get_call_graph` call [tests/test_callgraph.py:55-84]().
4.  **Node Classification**: The graph distinguishes between internal methods and `ExternalMethod` objects (representing Android API calls) [tests/test_callgraph.py:20-24]().

### Export Formats
Androguard supports several graph exchange formats via the `--format` flag:
*   **GML**: Graph Modelling Language.
*   **GEXF**: Graph Exchange XML Format.
*   **GraphML**: XML-based format for graphs.
*   **Pajek**: `.net` format for large network analysis.

Sources: [androguard/cli/cli.py:589-729](), [tests/test_callgraph.py:10-93]()

---

## Interactive Shell: `androlyze`

The `analyze` command launches an interactive IPython session, pre-configured with the analysis of a target file [androguard/cli/cli.py:429-447]().

### Session State
The shell environment is populated with standard variables via the `Session` object [androguard/session.py:21-21]():
*   `a`: The `APK` object for manifest and resource access.
*   `d`: A list of `DEX` objects.
*   `dx`: The `Analysis` object for cross-references and data flow.

**Interactive Initialization Sequence**
```mermaid
sequenceDiagram
    participant User
    participant CLI as cli.py:analyze()
    participant Main as main.py:androlyze_main()
    participant Session as session.py:Session
    participant IP as IPython

    User->>CLI: androguard analyze myapp.apk
    CLI->>Main: androlyze_main(file)
    Main->>Session: s = Session()
    Main->>Session: s.add(file)
    Session-->>Main: (apk, dex, analysis)
    Main->>IP: start_ipython(user_ns={'a': a, 'd': d, 'dx': dx})
    IP-->>User: [1] In: 
```
Sources: [androguard/cli/cli.py:429-447](), [androguard/cli/main.py:274-372](), [androguard/session.py:21-21]()

---

# Page: Dynamic Analysis Commands

# Dynamic Analysis Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/message.py](androguard/message.py)
- [androguard/pentest/__init__.py](androguard/pentest/__init__.py)
- [androguard/pentest/modules/code_loading/native.js](androguard/pentest/modules/code_loading/native.js)
- [androguard/pentest/modules/helpers/pinning/ssl.js](androguard/pentest/modules/helpers/pinning/ssl.js)
- [androguard/ui/__init__.py](androguard/ui/__init__.py)
- [androguard/ui/data_types.py](androguard/ui/data_types.py)
- [requirements.txt](requirements.txt)
- [tests/test_callgraph.py](tests/test_callgraph.py)

</details>



This page documents the `trace`, `dtrace`, and `dump` CLI subcommands, which interface with the Frida framework for live instrumentation and runtime analysis of Android applications.

## Dynamic Analysis Overview

Androguard's dynamic analysis capabilities are built upon the `Pentest` class [androguard/pentest/__init__.py:24-24](), which acts as a bridge between Python and Frida's JavaScript-based instrumentation engine. The CLI subcommands provide different entry points into this system, supporting both fresh application spawns and attaching to existing processes.

### Instrumentation Architecture

The dynamic analysis pipeline involves three primary components:
1.  **CLI Dispatcher**: Handles user arguments and initializes the `Pentest` environment [androguard/cli/cli.py:450-553]().
2.  **Pentest Engine**: Manages the Frida session, script composition, and message handling [androguard/pentest/__init__.py:25-37]().
3.  **DynamicUI**: A `prompt_toolkit`-based terminal interface that displays real-time events and allows for interaction during a tracing session [androguard/ui/__init__.py:55-71]().

**Dynamic Analysis Component Interaction**
```mermaid
graph TD
    subgraph "CLI Layer (androguard/cli/cli.py)"
        trace_cmd["trace()"]
        dtrace_cmd["dtrace()"]
        dump_cmd["dump()"]
    end

    subgraph "Logic Layer (androguard/pentest/__init__.py)"
        PT["Pentest Class"]
        AG_MSG["androguard_message_handler()"]
    end

    subgraph "UI Layer (androguard/ui/__init__.py)"
        DUI["DynamicUI"]
        MSGQ["input_queue (Queue)"]
    end

    subgraph "Frida Environment"
        FS["Frida Session"]
        JS["JavaScript Modules (.js)"]
    end

    trace_cmd --> PT
    dtrace_cmd --> PT
    PT --> FS
    FS --> JS
    JS -- "send({id: 'AG-EVENT', ...})" --> AG_MSG
    AG_MSG -- "MessageEvent" --> MSGQ
    MSGQ --> DUI
```
Sources: [androguard/cli/cli.py:450-553](), [androguard/pentest/__init__.py:24-144](), [androguard/ui/__init__.py:55-60](), [androguard/message.py:5-15]()

## CLI Subcommands

### `trace` and `dtrace`
These commands initiate live instrumentation. 
*   **`trace`**: Used for live analysis where Androguard spawns the application. It can optionally install the APK before starting [androguard/pentest/__init__.py:90-91]().
*   **`dtrace`**: Attaches to a package that is already running on the device [androguard/cli/cli.py:503-529]().

Both commands invoke `Pentest.attach_package()`, which enables **spawn gating** to ensure that any child processes spawned by the application are also hooked [androguard/pentest/__init__.py:112-112]().

### `dump`
The `dump` command is used to extract information from a running process, such as memory-resident DEX files or specific object states, using the `androdump_main` logic [androguard/cli/cli.py:19-19]().

Sources: [androguard/cli/cli.py:450-553](), [androguard/pentest/__init__.py:93-128]()

## The Pentest Engine

The `Pentest` class coordinates the injection of JavaScript modules into the target process. It maintains a list of internal utility scripts, such as `utils.js` [androguard/pentest/__init__.py:35-35](), and allows for the dynamic loading of various bypass or monitoring modules.

### Script Composition
Scripts are wrapped in `Java.perform()` blocks to ensure they run within the context of the Dalvik/ART VM [androguard/pentest/__init__.py:82-89]().

### Message Handling
The engine uses `androguard_message_handler` to process incoming JSON messages from Frida [androguard/pentest/__init__.py:144-151](). Messages are categorized by their `id` field:
*   **`AG-EVENT`**: Represents a hooked function call. It captures the `stacktrace`, parameters, and return value [androguard/pentest/__init__.py:154-186]().
*   **`AG-SYSTEM`**: Used for internal system notifications or instrumentation status [androguard/pentest/__init__.py:190-218]().

**Code Entity Mapping: Message Processing**
```mermaid
graph LR
    subgraph "Frida (JS Space)"
        agPacket["agPacket()"]
        agSysPacket["agSysPacket()"]
    end

    subgraph "Pentest (Python Space)"
        Handler["androguard_message_handler()"]
        ME["MessageEvent"]
        MS["MessageSystem"]
    end

    subgraph "Storage & UI"
        SESS["Session.insert_event()"]
        DUI["DynamicUI.all_transactions"]
    end

    agPacket -- "payload: AG-EVENT" --> Handler
    agSysPacket -- "payload: AG-SYSTEM" --> Handler
    Handler -- "Instantiate" --> ME
    Handler -- "Instantiate" --> MS
    ME --> SESS
    ME --> DUI
```
Sources: [androguard/pentest/__init__.py:144-218](), [androguard/message.py:5-25](), [androguard/ui/data_types.py:6-58]()

## DynamicUI Interface

When a tracing session begins, Androguard launches a `DynamicUI` instance [androguard/ui/__init__.py:55-71](). This is a full-screen terminal application built with `prompt_toolkit`.

### Key Components
*   **Transaction Table**: Displays a list of captured events (`MessageEvent` or `MessageSystem`) in real-time [androguard/ui/widget/transactions.py:1-31]().
*   **Details Pane**: Shows expanded information for the selected transaction, including parameters and stack traces [androguard/ui/widget/details.py:1-27]().
*   **Filtering**: Users can press `f` to open a filter panel, allowing them to isolate specific calls or packages [androguard/ui/__init__.py:183-195]().
*   **Logging**: The UI uses an `input_queue` to receive new messages from the `Pentest` thread without blocking the interface [androguard/ui/__init__.py:60-61]().

### Interaction Logic
The UI supports keyboard shortcuts for navigation:
*   `Tab`: Cycle focus between the transaction list and the details pane [androguard/ui/__init__.py:80-85]().
*   `q`: Exit the application and detach from the Frida session [androguard/ui/__init__.py:173-176]().
*   `c-c`: Copy the contents of the active frame to the clipboard [androguard/ui/__init__.py:196-199]().

Sources: [androguard/ui/__init__.py:55-201](), [androguard/ui/data_types.py:6-94](), [androguard/message.py:1-25]()

---

# Page: Static Analysis

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)

</details>



Static Analysis in Androguard refers to the process of examining Android applications without executing them. This page provides an overview of Androguard's static analysis capabilities, explaining the architecture, core components, and how they work together to extract information from APK files, DEX bytecode, XML resources, and other Android application components.

For dynamic analysis capabilities, see [Dynamic Analysis](#7).

## Architecture Overview

Androguard's static analysis system consists of several interconnected components that process different aspects of an Android application. The pipeline typically moves from raw file identification to structured object parsing, followed by a comprehensive cross-reference (XREF) resolution phase.

```mermaid
graph TD
    APK_File["Android APK"] --> Identify["androguard.core.androconf.is_android_raw"]
    
    subgraph "Core Parsers"
        Identify --> APK["androguard.core.apk.APK"]
        Identify --> DEX["androguard.core.dex.DEX"]
        Identify --> AXML["androguard.core.axml.AXMLParser"]
        Identify --> ARSC["androguard.core.axml.ARSCParser"]
    end
    
    subgraph "Analysis Engine"
        APK --> DX["androguard.core.analysis.analysis.Analysis"]
        DEX --> DX
        DX --> XREF["create_xref()"]
        XREF --> Graph["get_call_graph()"]
    end
    
    subgraph "Persistence"
        DX --> Session["androguard.session.Session"]
    end
```

Sources: [androguard/core/androconf.py:134-163](), [androguard/core/analysis/analysis.py:370-400](), [androguard/misc.py:31-80]()

## Analysis Workflow

The following diagram illustrates the typical workflow when performing static analysis with Androguard, specifically through the high-level `AnalyzeAPK` and `AnalyzeDex` entry points found in `androguard.misc`.

```mermaid
sequenceDiagram
    participant User
    participant Misc as "androguard.misc.AnalyzeAPK"
    participant APK as "APK Class"
    participant DEX as "DEX Class"
    participant Analysis as "Analysis Engine"
    
    User->>Misc: AnalyzeAPK("app.apk")
    Misc->>APK: APK(filename)
    Note over APK: Extracts Manifest, Resources, DEX
    Misc->>Analysis: Analysis()
    
    loop For each DEX in APK
        Misc->>DEX: DEX(dex_bytes)
        Misc->>Analysis: add(dex_obj)
        Note right of Analysis: Wraps in ClassAnalysis / MethodAnalysis
    end
    
    Misc->>Analysis: create_xref()
    Note over Analysis: Resolves Method/Field/String references
    
    Misc->>User: Return (a, d, dx)
```

Sources: [androguard/misc.py:31-80](), [androguard/core/analysis/analysis.py:445-470](), [androguard/core/androconf.py:119-132]()

## Core Components

### APK Parser
The APK parser is responsible for extracting and analyzing the contents of APK files. It handles the ZIP structure, parses the `AndroidManifest.xml`, and resolves resource references.
*   **For details, see [APK Analysis](#5.1)**.

### DEX Parser
The DEX parser analyzes Dalvik Executable (DEX) files. It validates headers, parses ID sections (Strings, Types, Protos, Fields, Methods), and decodes bytecode instructions.
*   **For details, see [DEX Analysis](#5.2)**.

### AXML and Resource Parser
Androguard includes a state-machine based parser for Android Binary XML (AXML) and the `resources.arsc` table. This allows for the resolution of resource IDs to actual values (e.g., strings, layouts).
*   **For details, see [AXML Analysis](#5.3)**.

### Analysis Engine
The `Analysis` class in `androguard.core.analysis.analysis` acts as a container that links multiple DEX files together. It provides the infrastructure for:
*   **Cross-References**: Tracking where methods are called or fields are accessed via `REF_TYPE` [androguard/core/analysis/analysis.py:30-49]().
*   **Basic Block Construction**: Grouping instructions into `DEXBasicBlock` objects [androguard/core/analysis/analysis.py:179-217]().
*   **Exception Analysis**: Mapping try-catch blocks to bytecode ranges [androguard/core/analysis/analysis.py:51-82]().

Sources: [androguard/core/analysis/analysis.py:113-222](), [androguard/core/analysis/analysis.py:370-400]()

## Cross-References and Call Graphs

Androguard constructs a multi-dimensional map of code relationships. This includes:
*   **XREF_TO / XREF_FROM**: Identifying callers and callees for any given method.
*   **Field Access**: Tracking where specific fields are read or written.
*   **String Usage**: Finding every method that references a specific string literal.

These relationships can be exported as a `networkx` graph object using `get_call_graph()` or visualized as a Control Flow Graph (CFG).
*   **For details, see [Cross-References and Call Graphs](#5.4)**.

Sources: [androguard/core/analysis/analysis.py:552-683](), [androguard/core/analysis/analysis.py:1149-1180]()

## Usage Examples

### Quick Analysis
The `AnalyzeAPK` function is the most common entry point for static analysis.

```python
from androguard.misc import AnalyzeAPK

# a: APK object, d: list of DEX objects, dx: Analysis object
a, d, dx = AnalyzeAPK("my_app.apk") # [androguard/misc.py:31-48]()
```

### Decompiler Integration
Androguard integrates the DAD decompiler to provide Java-like source code from the analyzed DEX structures.

```python
from androguard.decompiler.decompiler import DecompilerDAD

# Attach decompiler to DEX objects
for dex in d:
    dex.set_decompiler(DecompilerDAD(dex, dx)) # [androguard/decompiler/decompiler.py:38-52]()
```

Sources: [androguard/misc.py:31-80](), [androguard/decompiler/decompiler.py:38-52]()

## Further Reading

- [APK Analysis](#5.1) — AndroidManifest, Resources, and Signatures.
- [DEX Analysis](#5.2) — Bytecode, ID sections, and Class definitions.
- [AXML Analysis](#5.3) — Binary XML and Resource Table resolution.
- [Cross-References and Call Graphs](#5.4) — XREFs, CFGs, and Graph exports.

---

# Page: APK Analysis

# APK Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/apk/__init__.py](androguard/core/apk/__init__.py)
- [tests/data/APK/CertChain.apk](tests/data/APK/CertChain.apk)
- [tests/data/APK/apksig/v31-ec-p256-2-tgt-33-1-tgt-28-targetSdk-30.apk](tests/data/APK/apksig/v31-ec-p256-2-tgt-33-1-tgt-28-targetSdk-30.apk)
- [tests/test_apk.py](tests/test_apk.py)

</details>



APK Analysis in Androguard provides a comprehensive set of tools for extracting and analyzing information from Android application packages (APKs). This page explains how to use Androguard to analyze APK files, extract essential components like the `AndroidManifest.xml`, certificates, resources, and other key elements.

## Overview of APK Analysis

An APK file is a ZIP archive containing compiled code, resources, and metadata. The `APK` class in Androguard is the primary interface for parsing these archives. It leverages specialized parsers for different binary formats found within the APK.

Title: APK Component Mapping
```mermaid
graph TD
    APK["APK Object (androguard.core.apk.APK)"]
    APK --> Manifest["AndroidManifest.xml (AXMLParser)"]
    APK --> Resources["resources.arsc (ARSCParser)"]
    APK --> Dex["DEX Files (classes.dex, ...)"]
    APK --> Meta["META-INF/ (Signatures & Certificates)"]
    
    subgraph "Internal Parsers"
    AXML["AXMLParser"]
    ARSC["ARSCParser"]
    CERT["Signature Verification (v1, v2, v3, v3.1)"]
    end
    
    Manifest -.-> AXML
    Resources -.-> ARSC
    Meta -.-> CERT
```

Sources: [androguard/core/apk/__init__.py:288-597](), [androguard/misc.py:31-80]()

## Basic APK Analysis

The primary entry point for APK analysis is the `AnalyzeAPK` function in the `misc` module. This function returns a tuple containing the `APK` object, a list of `DEX` objects, and an `Analysis` object.

```python
from androguard.misc import AnalyzeAPK

# Analyze an APK file
a, d, dx = AnalyzeAPK("path/to/your.apk")
```

Sources: [androguard/misc.py:31-80](), [tests/test_apk.py:27-35]()

## Working with the APK Object

The `APK` class parses the ZIP structure and provides high-level APIs to access Android-specific components. It maintains an internal `ZipFile` object to access raw entries.

### Basic Information and SDK Versions
Androguard extracts versioning information directly from the `AndroidManifest.xml` via the `AXMLParser`.

```python
package_name = a.get_package()
app_name = a.get_app_name()
target_sdk = a.get_target_sdk_version()
min_sdk = a.get_min_sdk_version()
```

Sources: [androguard/core/apk/__init__.py:584-634](), [androguard/core/apk/__init__.py:1742-1778]()

### Manifest and Component Analysis
The manifest is parsed into an `lxml` object, allowing for queries against activities, services, receivers, and providers. The `APK` class provides helper methods to filter these components.

| Component | Method | Description |
|---|---|---|
| **Activities** | `get_activities()` | Returns a list of all activity names. |
| **Main Activity** | `get_main_activity()` | Identifies the entry point activity. |
| **Services** | `get_services()` | Returns a list of service names. |
| **Receivers** | `get_receivers()` | Returns a list of broadcast receivers. |
| **Providers** | `get_providers()` | Returns a list of content providers. |

Sources: [androguard/core/apk/__init__.py:1780-2241]()

### Permission Analysis
Androguard distinguishes between requested permissions and permissions declared by the application itself. It also maps protection levels (e.g., `dangerous`, `signature`) using internal flags defined in `protection_flags_to_attributes`.

```python
# List of all requested permissions
permissions = a.get_permissions()

# Detailed permission flags mapping
from androguard.core.apk import protection_flags_to_attributes
# Mapping hex flags to names like 'dangerous' or 'normal'
```

Sources: [androguard/core/apk/__init__.py:60-90](), [androguard/core/apk/__init__.py:2243-2332]()

## Certificate and Signature Verification

Androguard supports the full evolution of Android APK signing schemes. It uses `asn1crypto` and `cryptography` to parse and verify certificates and signatures.

### Supported Schemes
*   **v1 (JAR signing):** Verified via `META-INF/*.RSA` or `*.DSA` files.
*   **v2 (APK Signature Scheme v2):** Introduced in Android 7.0, signs the whole file and is stored in the APK Signing Block.
*   **v3/v3.1 (APK Signature Scheme v3):** Supports rotation of certificates and proof-of-lineage.

```python
# Check signature presence
is_v1 = a.is_signed_v1()
is_v2 = a.is_signed_v2()
is_v3 = a.is_signed_v3()
is_v31 = a.is_signed_v31()

# Get certificate details
certs = a.get_certificates_v2() # Returns list of asn1crypto.x509.Certificate
```

The `APKV2SignedData`, `APKV3SignedData`, and `APKV31SignedData` classes encapsulate the signed data blocks, including digests, certificates, and additional attributes like stripping protection.

Sources: [androguard/core/apk/__init__.py:157-252](), [androguard/core/apk/__init__.py:3030-3097](), [tests/test_apk.py:145-184]()

## Resource Resolution (ARSC)

The `ARSCParser` is used to resolve resource references (e.g., `@string/app_name` to "My App"). This is critical because many manifest attributes are references to the `resources.arsc` table rather than literal strings.

```python
# Get the resources parser
arsc = a.get_android_resources()

# Resolve a resource ID to its name
res_name = arsc.get_resource_xml_name(0x7F040001)

# Get strings for a specific locale
strings = arsc.get_string_resources(package_name, locale="de")
```

Androguard handles complex resource configurations via `ARSCResTableConfig`, which manages variations based on SDK version, density, and language.

Sources: [androguard/core/axml/__init__.py:47-48](), [androguard/core/axml/__init__.py:2054-2060](), [tests/test_arsc.py:40-120]()

## Technical Architecture

The following diagram bridges the natural language concepts of "APK Components" to the specific classes in the codebase.

Title: APK Analysis Class Relationships
```mermaid
classDiagram
    class APK {
        +zip: ZipFile
        +axml: dict
        +arsc: ARSCParser
        +get_android_manifest_axml()
        +get_certificates_v2()
        +get_all_dex()
    }
    class ARSCParser {
        +packages: dict
        +get_resource_xml_name(res_id)
        +get_string_resources(package, locale)
    }
    class AXMLParser {
        +get_xml_obj()
        +get_package()
    }
    class APKV2SignedData {
        +certificates: list
        +digests: list
        +additional_attributes: bytes
    }
    class APKV3SignedData {
        +minSDK: int
        +maxSDK: int
    }
    class APKV31SignedData {
        +rotation_attr: bytes
    }

    APK *-- ARSCParser : resolves resources
    APK *-- AXMLParser : parses manifest
    APK -- APKV2SignedData : contains v2 signature
    APKV2SignedData <|-- APKV3SignedData : extends
    APKV3SignedData <|-- APKV31SignedData : extends
```

Sources: [androguard/core/apk/__init__.py:157-252](), [androguard/core/apk/__init__.py:288-350](), [androguard/core/axml/__init__.py:47-49]()

## Multi-DEX Support

Modern Android applications often exceed the 64k method limit and are split into multiple DEX files (`classes.dex`, `classes2.dex`, etc.). Androguard's `APK` class automatically detects and extracts all DEX files.

```python
# Get raw bytes of all DEX files
all_dex_data = a.get_all_dex()

# Number of DEX files found
dex_count = len(list(all_dex_data))
```

In the `AnalyzeAPK` workflow, these are automatically converted into a list of `DEX` objects and aggregated into a single `Analysis` object for cross-file XREF resolution.

Sources: [androguard/core/apk/__init__.py:2898-2941](), [tests/test_apk.py:56-64]()

## Practical Analysis Examples

### Certificate Fingerprinting
To identify an app's developer, you can extract the SHA-256 fingerprint of the signing certificate.

```python
import hashlib
from androguard.core.apk import APK

a = APK("my_app.apk")
cert_der = a.get_certificate_der(a.get_signature_name())
sha256_fingerprint = hashlib.sha256(cert_der).hexdigest()
```

Sources: [tests/test_apk.py:122-143]()

### Locale-Specific Resource Extraction
You can iterate through all supported locales and extract localized strings using the `ARSCParser`.

```python
arsc = a.get_android_resources()
package = arsc.get_packages_names()[0]
for locale in arsc.get_locales(package):
    print(f"Locale: {locale}")
    # Extract strings for this locale...
```

Sources: [tests/test_arsc.py:121-149]()

---

# Page: DEX Analysis

# DEX Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/axml/__init__.py](androguard/core/axml/__init__.py)
- [androguard/core/dex/__init__.py](androguard/core/dex/__init__.py)
- [androguard/core/dex/dex_types.py](androguard/core/dex/dex_types.py)
- [androguard/core/mutf8/__init__.py](androguard/core/mutf8/__init__.py)
- [androguard/util.py](androguard/util.py)
- [tests/test_analysis.py](tests/test_analysis.py)
- [tests/test_dex.py](tests/test_dex.py)

</details>



The DEX Analysis subsystem in Androguard provides comprehensive parsing and analysis capabilities for DEX (Dalvik Executable) files, which contain the compiled bytecode of Android applications. This system is responsible for extracting, processing, and analyzing DEX content to enable various higher-level functions like cross-referencing, control flow analysis, and decompilation.

For information about analyzing complete APK packages, see [APK Analysis](#5.1). For information about decompilation of DEX to Java source code, see [Decompilation](#6).

## Architecture Overview

The DEX Analysis system consists of specialized parsers, analyzers, and data structures that work together to provide a complete view of Android application code.

**DEX Analysis Architecture**
```mermaid
graph TD
    subgraph "DEX Parsing Layer [androguard/core/dex/__init__.py]"
        DEXFile["DEX File"] --> DEXObj["DEX Class"]
        DEXObj --> ClassDefItems["ClassDefItem"]
        DEXObj --> EncodedMethods["EncodedMethod"]
        DEXObj --> EncodedFields["EncodedField"]
        DEXObj --> StringData["StringIdItem"]
        EncodedMethods --> BytecodeData["Dalvik Bytecode"]
    end
    
    subgraph "Analysis Layer [androguard/core/analysis/analysis.py]"
        Analysis["Analysis Engine"] --> ClassAnalysis["ClassAnalysis"]
        Analysis --> MethodAnalysis["MethodAnalysis"] 
        Analysis --> FieldAnalysis["FieldAnalysis"]
        Analysis --> StringAnalysis["StringAnalysis"]
        Analysis --> XREFs["XREF_TO / XREF_FROM"]
        MethodAnalysis --> BasicBlocks["DVMBasicBlock"]
        BasicBlocks --> CFG["Control Flow Graphs"]
    end
    
    DEXObj --> Analysis
    ClassDefItems --> ClassAnalysis
    EncodedMethods --> MethodAnalysis
    EncodedFields --> FieldAnalysis
    StringData --> StringAnalysis
    BytecodeData --> BasicBlocks
```

Sources: [androguard/core/dex/__init__.py:38-400](), [androguard/core/analysis/analysis.py:5-100]()

## DEX Parser

The DEX Parser is responsible for reading and interpreting DEX file content. It validates headers, handles LEB128 encoding, and parses the internal ID sections.

### DEX File Structure

DEX files follow a specific format designed for the Android platform. Androguard validates the magic bytes (e.g., `dex\n035\0`) during initialization [androguard/core/dex/__init__.py:38-43]().

| Section | Code Entity | Description |
|---------|-------------|-------------|
| Header | `HeaderItem` | Magic values, checksums, and offsets [androguard/core/dex/__init__.py:1658-1750]() |
| String IDs | `StringIdItem` | References to all string constants [androguard/core/dex/__init__.py:1774-1815]() |
| Type IDs | `TypeIdItem` | References to class type descriptors [androguard/core/dex/__init__.py:1840-1866]() |
| Proto IDs | `ProtoIdItem` | Method prototype information [androguard/core/dex/__init__.py:1869-1915]() |
| Field IDs | `FieldIdItem` | Field identifiers [androguard/core/dex/__init__.py:1918-1960]() |
| Method IDs | `MethodIdItem` | Method identifiers [androguard/core/dex/__init__.py:1963-2005]() |
| Class Defs | `ClassDefItem` | Class definitions with methods and fields [androguard/core/dex/__init__.py:2008-2135]() |

### Data Encoding: LEB128
Androguard implements `read_uleb128` and `read_sleb128` to handle the variable-length integer encoding used extensively in DEX for offsets and indices [androguard/core/dex/__init__.py:136-168]().

### The DEX Class
The `DEX` class processes the file structure and provides access to all components:
- `get_classes()`: Returns `ClassDefItem` objects [androguard/core/dex/__init__.py:2544-2550]().
- `get_methods()`: Returns `EncodedMethod` objects [androguard/core/dex/__init__.py:2572-2578]().
- `get_fields()`: Returns `EncodedField` objects [androguard/core/dex/__init__.py:2558-2564]().

Sources: [androguard/core/dex/__init__.py:136-2600]()

## Analysis Engine

The Analysis engine builds upon the raw DEX parsing to provide higher-level analysis, such as cross-references and search capabilities.

**Core Components in Analysis Engine**
```mermaid
graph LR
    A["Analysis [analysis.py]"] --- CA["ClassAnalysis"]
    A --- MA["MethodAnalysis"]
    A --- FA["FieldAnalysis"]
    A --- SA["StringAnalysis"]
    
    MA --- BB["DVMBasicBlock"]
    BB --- INS["Instruction"]
    
    MA -.- XREF1["XREF_TO / XREF_FROM"]
    CA -.- XREF2["XREF_TO / XREF_FROM"]
    FA -.- XREF3["XREF_READ / XREF_WRITE"]
    SA -.- XREF4["XREF_FROM"]
```

Sources: [androguard/core/analysis/analysis.py:370-1200]()

### The Analysis Class
The `Analysis` class is the central coordinator for multi-DEX analysis [androguard/core/analysis/analysis.py:1210-1600](). It is responsible for:
1. Creating and managing analysis objects for classes, methods, fields, and strings.
2. Generating cross-references via `create_xref()` [androguard/core/analysis/analysis.py:1270-1350]().
3. Distinguishing between internal and external components (e.g., `get_external_classes()` vs `get_internal_classes()`) [androguard/core/analysis/analysis.py:1415-1440]().

### Cross-References (XREFs)
XREFs track relationships between code elements. Androguard populates these by scanning bytecode instructions for specific kinds of operands defined in `Kind` [androguard/core/dex/dex_types.py:8-40]().

| XREF Type | Method in Analysis | Description |
|-----------|--------------------|-------------|
| Method-to-Method | `MethodAnalysis.get_xref_to()` | Tracks method calls [androguard/core/analysis/analysis.py:650-660]() |
| Method-to-Field | `FieldAnalysis.get_xref_read()` | Tracks field access [androguard/core/analysis/analysis.py:960-970]() |
| Class-to-Class | `ClassAnalysis.get_xref_to()` | Tracks inheritance and instantiation [androguard/core/analysis/analysis.py:1800-1820]() |
| String Usage | `StringAnalysis.get_xref_from()` | Tracks code referencing a specific string [androguard/core/analysis/analysis.py:870-880]() |

Sources: [androguard/core/analysis/analysis.py:570-1000](), [androguard/core/dex/dex_types.py:8-40]()

## Method Analysis

The `MethodAnalysis` class performs detailed analysis of method bytecode [androguard/core/analysis/analysis.py:370-810]().

### Basic Blocks
Androguard partitions methods into `DVMBasicBlock` objects. A basic block is a sequence of instructions with a single entry and exit point. This is computed in `_create_basic_block()` [androguard/core/analysis/analysis.py:113-176]().

### Access Flags
Method and class visibility/properties are parsed into access flags (e.g., `PUBLIC`, `STATIC`, `CONSTRUCTOR`). These are used to verify permissions and properties during static analysis [tests/test_dex.py:61-120]().

### HiddenAPI Class Data
Androguard supports parsing `HiddenApiClassDataItem`, which contains restriction flags for Android's hidden API list, introduced in later DEX versions [androguard/core/dex/__init__.py:2280-2315]().

Sources: [androguard/core/analysis/analysis.py:113-810](), [tests/test_dex.py:61-120](), [androguard/core/dex/__init__.py:2280-2315]()

## Bytecode Instructions

Androguard parses Dalvik bytecode into instruction objects. The format follows the DEX specification, using `DALVIK_OPCODES_FORMAT` to determine the instruction structure [tests/test_dex.py:180-182]().

| Kind | Code Entity | Description |
|--------|----------------------|-----------------------|
| `Kind.STRING` | `STRING` | Indicates opcode argument is a string index [androguard/core/dex/dex_types.py:19-20]() |
| `Kind.METH` | `METH` | Indicates a method reference [androguard/core/dex/dex_types.py:17-18]() |
| `Kind.FIELD` | `FIELD` | Indicates a field reference [androguard/core/dex/dex_types.py:21-22]() |

Sources: [androguard/core/dex/dex_types.py:8-40](), [tests/test_dex.py:174-182]()

## Usage Workflow

**DEX Analysis Workflow**
```mermaid
sequenceDiagram
    participant User
    participant DEX as DEX [dex/__init__.py]
    participant Analysis as Analysis [analysis/analysis.py]
    
    User->>DEX: __init__(data)
    Note over DEX: Parses Header, IDs, ClassDefs
    User->>Analysis: __init__()
    User->>Analysis: add(dex_object)
    Analysis->>Analysis: Create ClassAnalysis/MethodAnalysis
    User->>Analysis: create_xref()
    Note over Analysis: Scans bytecode for references
    User->>Analysis: find_methods(methodname="...")
    Analysis->>User: List[MethodAnalysis]
```

### Example API Usage
The following demonstrates how to parse a DEX file and initialize analysis to find internal classes [tests/test_analysis.py:14-27]().

```python
from androguard.core.dex import DEX
from androguard.core.analysis.analysis import Analysis

# 1. Parse DEX
with open("classes.dex", "rb") as fd:
    d = DEX(fd.read())

# 2. Initialize Analysis
dx = Analysis(d)
dx.create_xref()

# 3. Access analyzed data
internal_classes = list(dx.get_internal_classes())
print(f"Found {len(internal_classes)} internal classes")
```

Sources: [tests/test_analysis.py:14-27](), [androguard/core/analysis/analysis.py:1270-1350]()

## Integration with Other Systems

DEX Analysis is the foundational layer for:
1. **APK Analysis**: `AnalyzeAPK` convenience function uses `DEX` and `Analysis` to process `classes.dex` inside APKs [tests/test_analysis.py:20-23]().
2. **Multi-DEX Support**: The `Analysis` class supports adding multiple DEX objects to a single analysis context, resolving references across files [tests/test_analysis.py:158-207]().
3. **External Reference Resolution**: Androguard creates `ExternalClass` and `ExternalMethod` stubs when a DEX file references types or methods not defined within the analyzed files [tests/test_analysis.py:196-199]().

Sources: [tests/test_analysis.py:20-207](), [androguard/core/analysis/analysis.py:1210-1600]()

---

# Page: AXML Analysis

# AXML Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/axml/__init__.py](androguard/core/axml/__init__.py)
- [androguard/core/axml/types.py](androguard/core/axml/types.py)
- [androguard/core/dex/__init__.py](androguard/core/dex/__init__.py)
- [androguard/util.py](androguard/util.py)
- [tests/data/APK/multiple_locale_appname_test.apk](tests/data/APK/multiple_locale_appname_test.apk)
- [tests/data/AXML/compact-entry.apk](tests/data/AXML/compact-entry.apk)
- [tests/test_arsc.py](tests/test_arsc.py)
- [tests/test_axml.py](tests/test_axml.py)
- [tests/test_types.py](tests/test_types.py)

</details>



## Introduction

This page explains Androguard's AXML (Android XML) analysis capabilities, which handle Android's binary XML format used in `AndroidManifest.xml` files, layout files, and other resource files. The AXML analysis components allow parsing, manipulation, and extraction of information from Android's binary XML format and resource tables (`.arsc`).

For information about APK analysis, see [APK Analysis](#5.1). For DEX code analysis, see [DEX Analysis](#5.2).

Sources: [androguard/core/axml/__init__.py:1-50](), [androguard/core/apk/__init__.py:1-30]()

## AXML File Format Overview

AXML is a binary encoding of XML used by Android. The binary format follows a chunk-based structure, starting with a file header followed by various chunks including string pools, resource maps, and XML content.

### Key Chunk Types
Androguard defines constants for these chunks based on the Android Open Source Project (AOSP) `ResourceTypes.h` definitions:

| Constant | Value | Description |
|----------|-------|-------------|
| `RES_NULL_TYPE` | 0x0000 | Null/Empty chunk |
| `RES_STRING_POOL_TYPE` | 0x0001 | String Pool containing all XML strings |
| `RES_TABLE_TYPE` | 0x0002 | Resource Table (`.arsc`) |
| `RES_XML_TYPE` | 0x0003 | Binary XML file |
| `RES_XML_START_NAMESPACE_TYPE` | 0x0100 | Beginning of a namespace mapping |
| `RES_XML_START_ELEMENT_TYPE` | 0x0102 | Beginning of an XML element/tag |
| `RES_XML_RESOURCE_MAP_TYPE` | 0x0180 | Map of resource IDs to attributes |

Sources: [androguard/core/axml/__init__.py:23-46](), [androguard/core/axml/__init__.py:109-110]()

## Core Components for AXML Analysis

### AXMLParser
The `AXMLParser` class is the foundation of AXML analysis. It implements a state machine to iterate through the binary chunks. It tracks the current state using variables like `START_DOCUMENT`, `START_TAG`, `END_TAG`, and `TEXT` [androguard/core/axml/__init__.py:59-64]().

### StringBlock
The `StringBlock` class manages the `ResStringPool_header` [androguard/core/axml/__init__.py:104-110](). It handles the extraction of strings, supporting both UTF-8 and UTF-16 encodings via the `UTF8_FLAG` [androguard/core/axml/__init__.py:47-49](). It also processes `styleCount` and `stylesOffset`, which can be indicators of packers if the counts are inconsistent [androguard/core/axml/__init__.py:144-150]().

### AXMLPrinter
The `AXMLPrinter` class utilizes `lxml` to output a readable XML representation. It handles attribute name fixing (e.g., handling invalid start characters or reserved prefixes) to ensure the generated XML is valid for standard parsers [tests/test_axml.py:117-130]().

### ARSCParser
The `ARSCParser` handles the `resources.arsc` file. It resolves resource IDs (e.g., `0x7f040001`) into their human-readable names (e.g., `@string/app_name`) by traversing the `ResTable_package`, `ResTable_type`, and `ResTable_typeSpec` chunks.

```mermaid
graph TD
    subgraph "AXML/ARSC Code Entity Space"
        AXMLP["AXMLParser"]
        STRB["StringBlock"]
        ARSCP["ARSCParser"]
        RESCONF["ARSCResTableConfig"]
        PRINTER["AXMLPrinter"]
        
        AXMLP -- "uses" --> STRB
        PRINTER -- "wraps" --> AXMLP
        ARSCP -- "filters by" --> RESCONF
    end

    subgraph "Data Flow"
        RAW["Binary AXML/ARSC"] --> AXMLP
        RAW --> ARSCP
        AXMLP -- "yields tags" --> PRINTER
        ARSCP -- "resolves ID" --> PRINTER
        PRINTER -- "generates" --> LXML["lxml.etree.Element"]
    end
```
Sources: [androguard/core/axml/__init__.py:104-187](), [tests/test_arsc.py:11-30]()

## Resource Resolution and Fallback Logic

Android resources are often qualified by configurations (locale, SDK version, screen density). `ARSCResTableConfig` represents these constraints [tests/test_arsc.py:21-29]().

### Resolution Pipeline
1. **Request**: A resource ID is requested via `get_resource_xml_name` [tests/test_arsc.py:97-108]().
2. **Filtering**: `get_type_configs` identifies all available configurations for that resource type [tests/test_arsc.py:151-153]().
3. **Fallback**: If a specific configuration (e.g., `da` locale) isn't found, Androguard uses fallback logic to return the default value (`\x00\x00`) [tests/test_arsc.py:177-210]().

### Resource Value Types
The `TYPE_TABLE` maps binary type codes to internal representation names [androguard/core/axml/__init__.py:67-82]():
- `TYPE_REFERENCE` (0x01): Resolves to `@package:type/name`
- `TYPE_INT_COLOR_ARGB8` (0x1c): Formats as hex color strings
- `TYPE_DIMENSION` (0x05): Uses `complexToFloat` to convert radix values into units like `dp` or `sp` [androguard/core/axml/__init__.py:97-101]().

Sources: [androguard/core/axml/__init__.py:67-82](), [androguard/core/axml/__init__.py:97-101](), [tests/test_arsc.py:177-210](), [androguard/core/axml/types.py:6-50]()

## Packer and Obfuscation Detection

The AXML parser includes heuristics to detect malformed files often produced by obfuscators or packers:
- **String Pool Mismatch**: Checking if `stringCount` matches the calculated size based on `stringsOffset` [androguard/core/axml/__init__.py:132-139]().
- **Style Offset Anomalies**: Detecting `stylesOffset` when `styleCount` is zero [androguard/core/axml/__init__.py:145-150]().
- **Alignment Issues**: Warning when string or style sections are not 4-byte aligned [androguard/core/axml/__init__.py:174-183]().
- **Name Fixing**: `_fix_name` handles cases where attribute names start with digits or contain illegal characters (e.g., `5foobar` -> `_5foobar`) [tests/test_axml.py:117-120]().

Sources: [androguard/core/axml/__init__.py:132-183](), [tests/test_axml.py:117-130]()

## System Resources
Androguard resolves framework-level resources (IDs starting with `0x01...`) using internal mappings. The `TYPE_TABLE` and `RADIX_MULTS` are used to decode complex values found in these system tables [androguard/core/axml/__init__.py:67-87]().

```mermaid
graph LR
    subgraph "Natural Language"
        Attr["Attribute Name: 'label'"]
        SysID["System Resource ID"]
    end

    subgraph "Code Entity Space"
        TT["TYPE_TABLE"]
        RM["RADIX_MULTS"]
        DU["DIMENSION_UNITS"]
        
        TT -- "maps" --> Type["TYPE_REFERENCE"]
        RM -- "calculates" --> Val["float"]
        DU -- "appends" --> Unit["dp/sp"]
    end
    
    SysID --> TT
    Attr --> TT
```
Sources: [androguard/core/axml/__init__.py:67-87](), [androguard/core/axml/types.py:1-50]()

## Practical Usage Examples

### Parsing Manifest for Permissions
The `APK` class uses the AXML pipeline to extract permissions from the manifest. It relies on `get_android_resources()` to return an `ARSCParser` instance for resolving string references [tests/test_arsc.py:40-42]().

```python
from androguard.core.apk import APK

a = APK("my_app.apk")
# Internally uses AXMLPrinter on AndroidManifest.xml
permissions = a.get_permissions() 
# Resolves @string/app_name using ARSCParser
app_name = a.get_app_name() 
```

### Comparing AXML vs Plain XML
The test suite uses `xml_compare` to validate that Androguard's `AXMLPrinter` output matches the expected structure, accounting for `aapt`-injected attributes like `debuggable` [tests/test_axml.py:31-60]().

Sources: [tests/test_axml.py:31-88](), [tests/test_arsc.py:40-50]()

---

# Page: Cross-References and Call Graphs

# Cross-References and Call Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/api_specific_resources/aosp_permissions/permissions_29.json](androguard/core/api_specific_resources/aosp_permissions/permissions_29.json)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [requirements.txt](requirements.txt)
- [tests/test_analysis.py](tests/test_analysis.py)
- [tests/test_callgraph.py](tests/test_callgraph.py)
- [tests/test_dex.py](tests/test_dex.py)

</details>



Cross-references and call graphs are essential components of Androguard's static analysis capabilities. This page explains how Androguard implements cross-references between various app elements (methods, fields, classes, strings) and how it builds and visualizes call graphs to help analysts understand application behavior.

For information about creating Control Flow Graphs for individual methods, see [Control Flow Analysis](#6.1).

## Understanding Cross-References (XREFs)

In Androguard, cross-references (XREFs) are references between different elements of an Android application. The `Analysis` engine tracks these references to build a complete picture of how app components interact.

### Types of Cross-References

Androguard tracks several types of cross-references, primarily defined within the `MethodAnalysis`, `ClassAnalysis`, `FieldAnalysis`, and `StringAnalysis` classes.

| XREF Type | Description | Reference Direction |
| --- | --- | --- |
| **Method XREFs** | Links between methods (calls) | `XREF_FROM` (called by), `XREF_TO` (calls) |
| **Field XREFs** | References to class fields | `XREF_READ` (reads), `XREF_WRITE` (writes) |
| **String XREFs** | References to string constants | `XREF_FROM` (used by) |
| **Class XREFs** | References to classes | `REF_NEW_INSTANCE`, `REF_CLASS_USAGE` |

Sources: [androguard/core/analysis/analysis.py:30-49](), [androguard/core/analysis/analysis.py:595-640]()

### XREF Implementation in Classes

All cross-reference information is stored within analysis objects that wrap the original DEX elements. The `Analysis` class acts as the central coordinator.

```mermaid
classDiagram
    class Analysis {
        +create_xref()
        +get_method(method)
        +get_class_analysis(class_name)
        +find_methods(classname, methodname)
        +find_strings(string_value)
        +get_call_graph()
    }
    class MethodAnalysis {
        +xrefto: set
        +xreffrom: set
        +xrefread: set
        +xrefwrite: set
        +add_xref_to(class_analysis, method_analysis, offset)
        +add_xref_from(class_analysis, method_analysis, offset)
        +get_xref_from()
        +get_xref_to()
    }
    class ClassAnalysis {
        +xrefto: set
        +xreffrom: set
        +xrefnewinstance: set
        +xrefconstclass: set
    }
    class FieldAnalysis {
        +xrefread: set
        +xrefwrite: set
        +add_xref_read(method_analysis, offset)
        +add_xref_write(method_analysis, offset)
    }
    class StringAnalysis {
        +xreffrom: set
        +add_xref_from(method_analysis, offset)
    }

    Analysis --> "many" MethodAnalysis : "manages methods"
    Analysis --> "many" ClassAnalysis : "manages classes"
    Analysis --> "many" FieldAnalysis : "manages fields"
    Analysis --> "many" StringAnalysis : "manages strings"
```

Sources: [androguard/core/analysis/analysis.py:370-626](), [androguard/core/analysis/analysis.py:812-887](), [androguard/core/analysis/analysis.py:906-1008](), [androguard/core/analysis/analysis.py:1149-1607]()

## Creating Cross-References

Cross-references are created via the `create_xref()` method. This method iterates through all classes and methods in the session, parsing instructions to identify interactions.

```mermaid
sequenceDiagram
    participant User
    participant Analysis as "Analysis.create_xref()"
    participant DEX as "DEX Objects"
    participant Methods as "EncodedMethod"
    
    User->>Analysis: "create_xref()"
    Note over Analysis: [androguard/core/analysis/analysis.py:1773]
    Analysis->>DEX: "iterate classes/methods"
    loop Instruction Parsing
        Analysis->>Methods: "get_instructions()"
        Note over Analysis: "Check opcodes (INVOKE_*, SGET, SPUT, etc.)"
        Analysis->>Analysis: "add_method_xref_to()"
        Analysis->>Analysis: "add_field_xref_read()"
        Analysis->>Analysis: "add_string_xref()"
    end
```

Sources: [androguard/core/analysis/analysis.py:1773-1973](), [androguard/misc.py:31-80](), [androguard/session.py:153-215]()

### Reference Type Constants

The `REF_TYPE` enum defines the specific opcodes Androguard looks for during `create_xref()`:

```python
class REF_TYPE(IntEnum):
    REF_NEW_INSTANCE = 0x22
    REF_CLASS_USAGE = 0x1C
    INVOKE_VIRTUAL = 0x6E
    INVOKE_SUPER = 0x6F
    INVOKE_DIRECT = 0x70
    INVOKE_STATIC = 0x71
    INVOKE_INTERFACE = 0x72
    # ... range variants ...
```

Sources: [androguard/core/analysis/analysis.py:30-49]()

## Search Utilities

The `Analysis` class provides powerful utilities to find specific entities before traversing their XREFs:

*   `find_methods(classname, methodname, descriptor, accessflags, no_external)`: Searches for methods using regex. [androguard/core/analysis/analysis.py:1506-1560]()
*   `find_classes(classname, no_external)`: Searches for classes using regex. [androguard/core/analysis/analysis.py:1484-1504]()
*   `find_strings(string_value)`: Searches for string constants. [androguard/core/analysis/analysis.py:1607-1621]()
*   `find_fields(classname, fieldname, fieldtype, accessflags, no_external)`: Searches for fields. [androguard/core/analysis/analysis.py:1562-1605]()

## Call Graphs and Visualizations

### The `get_call_graph()` Function
Androguard can generate a full application call graph using the `networkx` library. The `get_call_graph()` method allows filtering by class name, method name, or descriptor. It returns a `networkx.DiGraph` where nodes are `MethodAnalysis` or `ExternalMethod` objects.

```python
# Generate a networkx.DiGraph of the call graph
cg = dx.get_call_graph(classname="Lcom/app/MainActivity;")
```

Sources: [androguard/core/analysis/analysis.py:2025-2122](), [tests/test_callgraph.py:30-51]()

### CFG Visualization
For individual methods, Androguard provides DOT-based visualization utilities. These functions map `DEXBasicBlock` objects to graph nodes and use `pydot` for rendering.

*   `method2dot(method_analysis)`: Returns a DOT string representation of the Control Flow Graph. [androguard/core/bytecode.py:327-570]()
*   `method2png(filename, method_analysis)`: Saves the CFG as a PNG image. [androguard/core/bytecode.py:655-669]()
*   `method2format(filename, format, method_analysis)`: Exports to various formats (dot, png, jpg, etc.). [androguard/core/bytecode.py:572-637]()

```mermaid
flowchart TD
    MA["MethodAnalysis"] --> M2D["method2dot()"]
    M2D --> M2F["method2format()"]
    M2F --> PNG["method2png()"]
    
    subgraph "Graph Generation Logic [androguard/core/bytecode.py]"
        M2D -- "Iterate" --> BB["BasicBlocks"]
        BB -- "Extract" --> INS["Instruction"]
        BB -- "Follow" --> CHILD["childs (Edges)"]
    end
```

Sources: [androguard/core/bytecode.py:327-687](), [androguard/core/analysis/analysis.py:179-222]()

## Permission Mapping
Androguard can link methods to the Android permissions they require using `get_permissions()`. This is accomplished by loading API-specific mappings from JSON resources.

```python
# Find permissions used by a method
permissions = dx.get_permissions(["android.permission.INTERNET"])
for perm, methods in permissions.items():
    for m in methods:
        print(f"Method {m.name} requires {perm}")
```

Sources: [androguard/core/analysis/analysis.py:2124-2158](), [androguard/core/api_specific_resources/aosp_permissions/permissions_29.json:1-10]()

## Example Usage

```python
from androguard.misc import AnalyzeAPK

# 1. Ingest and run create_xref() automatically
a, d, dx = AnalyzeAPK("my_app.apk")

# 2. Find a sensitive method
methods = dx.find_methods(methodname="sendTextMessage")

for m in methods:
    # 3. Trace who calls this method (XREF_FROM)
    for class_analysis, method_analysis, offset in m.get_xref_from():
        print(f"Caller: {method_analysis.name} at offset {offset}")
    
    # 4. Export the Control Flow Graph
    from androguard.core.bytecode import method2png
    method2png(f"{m.name}_cfg.png", m)
```

Sources: [androguard/misc.py:31-80](), [androguard/core/analysis/analysis.py:614-640](), [androguard/core/bytecode.py:655-669]()

---

# Page: Decompilation

# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/decompiler/basic_blocks.py](androguard/decompiler/basic_blocks.py)
- [androguard/decompiler/dast.py](androguard/decompiler/dast.py)
- [androguard/decompiler/decompile.py](androguard/decompiler/decompile.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [androguard/decompiler/util.py](androguard/decompiler/util.py)

</details>



This page documents Androguard's decompilation system, centered around **DAD** (**D**AD is **A** **D**ecompiler). DAD is the internal decompiler that transforms Android DEX bytecode back into human-readable Java source code or structured Abstract Syntax Trees (ASTs).

## Overview

The decompilation pipeline converts `EncodedMethod` bytecode into higher-level representations by performing structural analysis on Control Flow Graphs (CFGs). The system is designed to wrap existing `Analysis` and `DEX` objects to provide on-demand decompilation of specific methods or classes.

The process follows these high-level phases:
1. **Graph Construction**: Transforming DEX instructions into a CFG of `BasicBlock` objects.
2. **Data Flow Analysis**: Performing register propagation, dead code elimination, and variable splitting.
3. **Control Flow Analysis**: Identifying loops, conditionals, and try-catch structures.
4. **Code Generation**: Emitting Java source code or a JSON-serializable AST.

Sources: [androguard/decompiler/decompiler.py:38-52](), [androguard/decompiler/decompile.py:143-220]()

## Decompilation Architecture

The `DecompilerDAD` class serves as the primary high-level interface, wrapping the lower-level `DvClass` and `DvMethod` logic. Unlike a monolithic decompiler, DAD can decompile entities on demand.

### System Mapping: Code Entities to Logic

The following diagram maps the natural language concepts of the decompilation pipeline to the specific code entities in the Androguard repository.

```mermaid
graph LR
    subgraph "InputSpace"
        DEX["DEX (androguard.core.dex)"]
        ANL["Analysis (androguard.core.analysis)"]
    end

    subgraph "DecompilerCore(DAD)"
        WRAPPER["DecompilerDAD (decompiler.py)"]
        DV_CLASS["DvClass (decompile.py)"]
        DV_METHOD["DvMethod (decompile.py)"]
    end

    subgraph "AnalysisPipeline"
        CFG["Graph (graph.py)"]
        STRUCT["identify_structures (control_flow.py)"]
        DATA["Dataflow (dataflow.py)"]
    end

    subgraph "OutputSpace"
        SRC["Writer (writer.py)"]
        AST["JSONWriter (dast.py)"]
    end

    WRAPPER -- "wraps" --> DV_CLASS
    WRAPPER -- "wraps" --> DV_METHOD
    DV_METHOD -- "builds" --> CFG
    CFG -- "analyzed_by" --> DATA
    DATA -- "structured_by" --> STRUCT
    STRUCT -- "Java_Source" --> SRC
    STRUCT -- "JSON/AST" --> AST
```
Sources: [androguard/decompiler/decompiler.py:38-52](), [androguard/decompiler/decompile.py:35-50]()

## Key Components

### DecompilerDAD
The `DecompilerDAD` class acts as the bridge between the core `Analysis` objects and the decompiler logic. It provides methods to retrieve source code or ASTs for methods (`MethodAnalysis`) and classes (`ClassDefItem`).

- `get_source_method(m)`: Decompiles a method to Java string [androguard/decompiler/decompiler.py:54-58]().
- `get_ast_method(m)`: Decompiles a method to a dictionary AST [androguard/decompiler/decompiler.py:60-64]().
- `display_source(m)`: Prints syntax-highlighted Java code to the terminal using `pygments` [androguard/decompiler/decompiler.py:66-72]().

Sources: [androguard/decompiler/decompiler.py:38-100]()

### DvMethod and DvClass
These classes are the workhorses of the decompiler. 
- **`DvMethod`**: Handles the lifecycle of a single method's decompilation, including parameter mapping [androguard/decompiler/decompile.py:121-130]() and exception handling [androguard/decompiler/decompile.py:114-114]().
- **`DvClass`**: Manages the decompilation of a class, including its fields and inner classes [androguard/decompiler/decompile.py:258-508]().

### Basic Blocks and Nodes
Code is represented as a graph of specialized blocks. The `BasicBlock` class in `androguard/decompiler/basic_blocks.py` is extended to represent specific Java control structures.

| Block Type | Class Name | File Reference |
| :--- | :--- | :--- |
| **Statement** | `StatementBlock` | [androguard/decompiler/basic_blocks.py:66-76]() |
| **Condition** | `CondBlock` | [androguard/decompiler/basic_blocks.py:140-167]() |
| **Loop** | `LoopBlock` | [androguard/decompiler/basic_blocks.py:227-239]() |
| **Switch** | `SwitchBlock` | [androguard/decompiler/basic_blocks.py:102-137]() |
| **Return** | `ReturnBlock` | [androguard/decompiler/basic_blocks.py:78-87]() |

Sources: [androguard/decompiler/basic_blocks.py:1-239]()

## Decompilation Pipeline

The `DvMethod.process()` method orchestrates the transformation from DEX to Java/AST.

```mermaid
sequenceDiagram
    participant M as DvMethod
    participant G as graph.py
    participant D as dataflow.py
    participant C as control_flow.py
    participant W as writer.py/dast.py

    M->>G: construct(start_block, var_to_name, exceptions)
    Note over G: Build CFG from DEXBasicBlocks
    M->>D: build_def_use(graph)
    M->>D: dead_code_elimination(graph)
    M->>D: register_propagation(graph)
    Note over D: Optimize registers into variables
    M->>G: split_if_nodes(graph)
    M->>G: simplify(graph)
    M->>C: identify_structures(graph)
    Note over C: Detect if/else, loops, switches
    M->>W: visit_node(entry)
    Note over W: Generate Java or JSON
```
Sources: [androguard/decompiler/decompile.py:143-220]()

## Output Modes

The decompiler supports two distinct output formats:

### 1. Java Source Code
Generated by the `Writer` class. It traverses the structured graph and emits standard Java syntax. This is the default mode used for manual analysis and terminal display.
- **Highlighting**: Uses `pygments` with `TerminalFormatter` for CLI output [androguard/decompiler/decompiler.py:69-72]().

### 2. AST / JSON (DAST)
Generated by `JSONWriter` in `dast.py`. This mode produces a dictionary containing the method's "triple" (class, name, descriptor), access flags, parameters, and a hierarchical body [androguard/decompiler/dast.py:92-99]().
- **Field ASTs**: Fields are also processed into ASTs via `get_field_ast` [androguard/decompiler/decompile.py:59-84]().

Sources: [androguard/decompiler/dast.py:25-99](), [androguard/decompiler/decompiler.py:60-64]()

## Child Pages

For detailed technical information on specific stages of the pipeline, see:
- **[Control Flow Analysis](#6.1)**: Details on `graph.py`, `control_flow.py`, and structural identification patterns.
- **[Java Code Generation](#6.2)**: Details on the `Writer` and `JSONWriter` implementations and DEX-to-Java expression mapping.

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/decompiler/control_flow.py](androguard/decompiler/control_flow.py)
- [androguard/decompiler/dataflow.py](androguard/decompiler/dataflow.py)
- [androguard/decompiler/graph.py](androguard/decompiler/graph.py)
- [androguard/decompiler/node.py](androguard/decompiler/node.py)
- [tests/test_annotations.py](tests/test_annotations.py)
- [tests/test_decompiler_dataflow.py](tests/test_decompiler_dataflow.py)
- [tests/test_decompiler_dominator.py](tests/test_decompiler_dominator.py)
- [tests/test_decompiler_rpo.py](tests/test_decompiler_rpo.py)
- [tests/test_loadorder.py](tests/test_loadorder.py)

</details>



## Purpose and Scope

This document details the control flow analysis system in Androguard, which is responsible for understanding and transforming the execution paths of Android application code. Control flow analysis is a crucial component of the decompilation process that converts Dalvik bytecode into human-readable Java source code or Abstract Syntax Trees (ASTs).

Control flow analysis in Androguard focuses on:
- Constructing control flow graphs (CFG) from basic blocks using the `Graph` class.
- Analyzing dominance relationships and performing interval analysis for loop detection.
- Recovering high-level control structures (if/else, loops, switch, try-catch) via structuring algorithms.
- Dataflow analysis, including Reaching Definitions, Def-Use (DU) chains, and Dead Code Elimination.

## Control Flow Analysis in the Decompilation Process

Control flow analysis is a key phase in Androguard's DAD (DAD is A Decompiler) pipeline. It operates as an intermediate layer between bytecode disassembly and final Java code generation.

Basic control flow blocks are first identified as `DEXBasicBlock` objects during the initial analysis phase. During decompilation, these are converted into `Node` objects within a `Graph` structure for high-level transformation.

Title: Control Flow Analysis Pipeline
```mermaid
flowchart TD
    subgraph "Decompilation Workflow [androguard/decompiler/decompile.py]"
        A["DEX Bytecode"] --> B["DEXBasicBlock Construction"]
        B --> C["Node Creation [build_node_from_block]"]
        C --> D["CFG Construction [Graph Class]"]
        D --> E["Control Flow Analysis [control_flow.py]"]
        E --> F["Dataflow Analysis [dataflow.py]"]
        F --> G["Structure Identification [identify_structures]"]
    end

    subgraph "Structure Recovery Detail" 
        E1["Dominance Analysis [dom_lt]"] --> E2["Interval Analysis [intervals]"]
        E2 --> E3["Loop Marking [mark_loop]"]
        E3 --> E4["If/Switch Structuring"]
    end
```
Sources: [androguard/decompiler/graph.py:30-40](), [androguard/decompiler/control_flow.py:34-116](), [androguard/decompiler/basic_blocks.py:21-25]()

## The Graph Class

The `Graph` class is the central data structure for CFG analysis. It represents a directed graph where nodes are basic blocks and edges represent execution flow.

### Key Features of the Graph Class
- **Entry/Exit**: Tracks specific `entry` and `exit` nodes [androguard/decompiler/graph.py:39-40]().
- **Edge Management**: Supports standard execution edges (`edges`) and exception handling edges (`catch_edges`) [androguard/decompiler/graph.py:42-45]().
- **Ordering**: Implements Reverse Post-Order (RPO) computation, which is essential for dataflow algorithms as it ensures a node is visited only after its predecessors [androguard/decompiler/graph.py:144-153]().
- **Dominance**: Provides the `immediate_dominators()` method, which typically utilizes the Lengauer-Tarjan algorithm (`dom_lt`) [androguard/decompiler/graph.py:214-215]().

Sources: [androguard/decompiler/graph.py:30-154]()

## Basic Block and Node Representation

Androguard uses a hierarchy of node types to represent different control flow behaviors. The `Node` class in `androguard/decompiler/node.py` is the base for these representations.

Title: Node and Structure Mapping
```mermaid
classDiagram
    class Node {
        +name: string
        +num: int
        +type: NodeType
        +looptype: LoopType
        +follow: dict
    }
    
    class NodeType {
        +is_cond: bool
        +is_switch: bool
        +is_stmt: bool
        +is_return: bool
    }

    Node <|-- BasicBlock
    BasicBlock <|-- StatementBlock
    BasicBlock <|-- CondBlock
    BasicBlock <|-- SwitchBlock
    BasicBlock <|-- TryBlock
    CondBlock <|-- LoopBlock
    
    note for Node "follow['loop'] tracks exit points\nlatch tracks loop back-edges"
```
Sources: [androguard/decompiler/node.py:60-123](), [androguard/decompiler/basic_blocks.py:66-309]()

### Key Node Subclasses
- **StatementBlock**: A sequence of instructions with no control flow changes inside [androguard/decompiler/basic_blocks.py:66]().
- **CondBlock**: Represents a conditional jump (e.g., `if-eq`) [androguard/decompiler/basic_blocks.py:134]().
- **LoopBlock**: A specialized conditional block that signifies the head of a loop [androguard/decompiler/basic_blocks.py:227]().
- **TryBlock / CatchBlock**: Encapsulates logic for exception handling boundaries [androguard/decompiler/basic_blocks.py:262-309]().

## Interval Analysis

To identify loops, Androguard implements **Interval Analysis**. This technique reduces the graph into "Intervals"—maximal subgraphs with a single entry point (header) that dominates all other nodes in the interval.

1.  **Interval Construction**: The `intervals(graph)` function partitions the graph into these logical units [androguard/decompiler/control_flow.py:34-90]().
2.  **Derived Sequence**: The `derived_sequence(graph)` iteratively collapses intervals into single nodes of a higher-level graph until a fixed point is reached [androguard/decompiler/control_flow.py:93-116]().
3.  **Loop Detection**: By checking for back-edges (edges to a node that dominates the source) within an interval, the `mark_loop` function identifies loop headers and their "latch" nodes [androguard/decompiler/control_flow.py:128-136]().

Sources: [androguard/decompiler/control_flow.py:34-137](), [androguard/decompiler/node.py:124-147]()

## Dataflow Analysis

The `androguard/decompiler/dataflow.py` module manages variable definitions and usage tracking through various optimizations.

### Reachable Definitions
The `BasicReachDef` class calculates which definitions of a variable (registers) reach which program points [androguard/decompiler/dataflow.py:27-78](). This forms the basis for:
- **Def-Use (DU) Chains**: Maps a variable definition to all its usages.
- **Use-Def (UD) Chains**: Maps a variable usage back to its possible definitions.

### Optimizations
- **Dead Code Elimination**: The `dead_code_elimination` function identifies instructions whose results are never used (and have no side effects) and removes them from the graph [androguard/decompiler/dataflow.py:116-146]().
- **Register Propagation**: Uses `clear_path` to determine if a value in a register can be safely moved or substituted across basic blocks without being overwritten or affected locally [androguard/decompiler/dataflow.py:162-185]().

Sources: [androguard/decompiler/dataflow.py:27-185]()

## High-level Structure Identification

Structure recovery transforms the flat CFG into structured blocks like `if-else` and `while` loops.

| Structure | Logic | Code Pointer |
| :--- | :--- | :--- |
| **Loop Type** | Categorizes loops as `is_pretest` (while), `is_posttest` (do-while), or `is_endless`. | [androguard/decompiler/control_flow.py:139-156]() |
| **If-Then-Else** | Identifies "follow" nodes where the two branches of a condition converge. | [androguard/decompiler/control_flow.py:205-242]() |
| **Loop Follow** | Calculates the first node executed after a loop terminates. | [androguard/decompiler/control_flow.py:158-188]() |

Sources: [androguard/decompiler/control_flow.py:139-242]()

---

# Page: Java Code Generation

# Java Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/decompiler/basic_blocks.py](androguard/decompiler/basic_blocks.py)
- [androguard/decompiler/dast.py](androguard/decompiler/dast.py)
- [androguard/decompiler/decompile.py](androguard/decompiler/decompile.py)
- [androguard/decompiler/instruction.py](androguard/decompiler/instruction.py)
- [androguard/decompiler/opcode_ins.py](androguard/decompiler/opcode_ins.py)
- [androguard/decompiler/util.py](androguard/decompiler/util.py)
- [androguard/decompiler/writer.py](androguard/decompiler/writer.py)
- [tests/data/native-decl/NativeOnly.dex](tests/data/native-decl/NativeOnly.dex)
- [tests/data/native-decl/NativeOnly.java](tests/data/native-decl/NativeOnly.java)
- [tests/parse_dex.py](tests/parse_dex.py)
- [tests/test_decompiler.py](tests/test_decompiler.py)
- [tests/test_decompiler_native.py](tests/test_decompiler_native.py)
- [tests/test_dexcodeparsing.py](tests/test_dexcodeparsing.py)
- [tests/test_rename.py](tests/test_rename.py)
- [tests/test_strings.py](tests/test_strings.py)

</details>



This page documents how Androguard transforms DEX bytecode into readable Java source code. The Java code generation is a critical component of Androguard's decompilation process, responsible for producing human-readable Java code from an optimized control flow graph representation. For information about the control flow analysis that precedes this step, see [Control Flow Analysis](6.1).

## Overview of the Java Code Generation Process

Androguard's Java code generation system transforms DEX bytecode into Java source code through a series of steps. The system leverages a visitor pattern to traverse restructured control flow graphs and generate appropriate Java syntax.

```mermaid
flowchart TD
    DEX["DEX Bytecode"] --> CFG["Control Flow Graph"]
    CFG --> Optimization["Optimized CFG"]
    Optimization --> ControlStructure["Identified Control Structures"]
    ControlStructure --> CodeGen["Java Code Generation (Writer)"]
    CodeGen --> JavaSource["Java Source Code"]
    
    ControlStructure --> AST["AST Generation (JSONWriter)"]
    AST --> JsonAST["JSON Output (dast.py)"]
```

The transformation pipeline converts raw DEX instructions into an Intermediate Representation (IR) defined in `instruction.py`, which is then processed by the `Writer` or `JSONWriter` classes.

Sources: [androguard/decompiler/decompile.py:143-219](), [androguard/decompiler/dast.py:16-17]()

## Core Components

The Java code generation system consists of several key components that work together:

```mermaid
classDiagram
    class DvClass {
        +process()
        +get_source()
    }
    
    class DvMethod {
        +process(doAST)
        +get_source()
        +get_ast()
    }
    
    class Writer {
        +write_method()
        +visit_ins(ins)
        +write_ind_visit_end()
    }

    class JSONWriter {
        +get_ast()
        +visit_node(node)
        +visit_ins(op)
    }
    
    class IRForm {
        <<abstract>>
        +visit(visitor)
        +get_type()
    }

    DvClass "1" *-- "n" DvMethod : contains
    DvMethod ..> Writer : uses for source
    DvMethod ..> JSONWriter : uses for AST
    Writer ..> IRForm : visits
    JSONWriter ..> IRForm : visits
```

The system follows a hierarchical structure:
- `DvClass` handles class-level decompilation and field initialization [androguard/decompiler/decompile.py:511-627]().
- `DvMethod` processes individual methods, initiating the CFG construction and dataflow analysis [androguard/decompiler/decompile.py:87-256]().
- The visitor classes (`Writer` and `JSONWriter`) traverse the control flow graph to generate code. `Writer` generates raw strings [androguard/decompiler/writer.py:37-60](), while `JSONWriter` produces a dictionary-based AST [androguard/decompiler/dast.py:25-99]().

Sources: [androguard/decompiler/decompile.py:87-256](), [androguard/decompiler/writer.py:37-60](), [androguard/decompiler/dast.py:25-99]()

## Intermediate Representation (IR) and Opcodes

Before code generation, DEX opcodes are mapped to IR expressions in `instruction.py`. The `opcode_ins.py` file contains the mapping logic that converts `Dalvik` instructions into `IRForm` objects.

### Key IR Expression Types
- `Variable`: Represents a Dalvik register [androguard/decompiler/instruction.py:140-165]().
- `Constant`: Represents literals (ints, strings, null) [androguard/decompiler/instruction.py:75-121]().
- `BinaryExpression`: Handles arithmetic like `+`, `-`, `*`, `/` [androguard/decompiler/instruction.py:312-355]().
- `InvokeInstruction`: Represents method calls (`invoke-virtual`, `invoke-static`, etc.) [androguard/decompiler/instruction.py:656-724]().

### Op Mappings
The `Op` class in `opcode_ins.py` defines the Java operator strings used during generation:
- `Op.ADD` = `'+'` [androguard/decompiler/opcode_ins.py:65-87]()
- `Op.EQUAL` = `'=='` [androguard/decompiler/opcode_ins.py:65-87]()
- `Op.INTSHL` = `'<<'` [androguard/decompiler/opcode_ins.py:65-87]()

Sources: [androguard/decompiler/opcode_ins.py:65-87](), [androguard/decompiler/instruction.py:21-72]()

## The Decompilation Pipeline

### 1. Method Processing
The `DvMethod.process()` function coordinates the entire pipeline [androguard/decompiler/decompile.py:143-219]():
1. **CFG Construction**: `graph.construct` builds the initial block graph [androguard/decompiler/decompile.py:170-171]().
2. **Dataflow Analysis**: `build_def_use`, `dead_code_elimination`, and `register_propagation` optimize register usage [androguard/decompiler/decompile.py:177-180]().
3. **Structure Identification**: `identify_structures` recognizes high-level constructs like `if/else` and `loops` [androguard/decompiler/decompile.py:199-200]().
4. **Writing**: Depending on the `doAST` flag, it invokes either `Writer` or `JSONWriter` [androguard/decompiler/decompile.py:205-219]().

### 2. Visitor Pattern for Code Generation
Each block type (e.g., `LoopBlock`, `CondBlock`) implements a `visit` method. The `Writer` class traverses these blocks, maintaining an indentation level (`self.ind`) and a buffer for the generated source [androguard/decompiler/writer.py:43-57]().

```mermaid
sequenceDiagram
    participant M as DvMethod
    participant W as Writer
    participant B as BasicBlock
    participant I as IRForm
    
    M->>W: write_method()
    W->>W: visit_node(entry)
    W->>B: node.visit(self)
    B->>W: visit_statement_node(node)
    loop for each instruction
        W->>I: ins.visit(self)
        I->>W: visit_assign / visit_invoke / etc.
    end
```

Sources: [androguard/decompiler/writer.py:153-219](), [androguard/decompiler/basic_blocks.py:71-73]()

## AST Generation (dast.py)

The `JSONWriter` in `dast.py` provides a simplified alternative to `writer.py`. Instead of text, it outputs a dictionary structure suitable for JSON serialization.

- **Data Flow**: It uses a `context` stack to manage nested statement blocks [androguard/decompiler/dast.py:40-53]().
- **Output**: The `get_ast()` method returns a dictionary containing the method `triple`, `flags`, `params`, and the recursive `body` [androguard/decompiler/dast.py:63-99]().

Sources: [androguard/decompiler/dast.py:25-99]()

## Terminal Output and Highlighting

While the core decompiler produces raw strings, Androguard utilizes `pygments` for syntax highlighting when displaying code in the terminal (e.g., in the `androlyze` shell). The `Writer` class supports an extended buffer (`buffer2`) that stores tuples of `(TYPE, STRING)`, allowing external highlighters to distinguish between keywords, method names, and literals [androguard/decompiler/writer.py:84-103]().

### Type Handling
Type descriptors are resolved using `util.get_type()`, which converts DEX descriptors (e.g., `Ljava/lang/String;`) into Java-style names (`java.lang.String`) [androguard/decompiler/util.py:205-224]().

Sources: [androguard/decompiler/writer.py:84-103](), [androguard/decompiler/util.py:205-224]()

## Handling Code-less Methods
For `native` or `abstract` methods that lack a Dalvik code item, Androguard generates a synthetic prototype. Since these methods have no register layout, the decompiler anchors the parameters using a simple 0..N-1 range [androguard/decompiler/writer.py:188-193]().

Sources: [androguard/decompiler/writer.py:188-193](), [tests/test_decompiler_native.py:2-8]()

---

# Page: Dynamic Analysis

# Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [androguard/pentest/__init__.py](androguard/pentest/__init__.py)
- [androguard/pentest/internal/utils.js](androguard/pentest/internal/utils.js)
- [androguard/pentest/modules/code_loading/native.js](androguard/pentest/modules/code_loading/native.js)
- [androguard/pentest/modules/helpers/pinning/ssl.js](androguard/pentest/modules/helpers/pinning/ssl.js)

</details>



Dynamic Analysis in Androguard provides runtime inspection and manipulation capabilities for Android applications. This system leverages Frida, a dynamic instrumentation toolkit, to monitor and modify the behavior of running Android applications. Unlike static analysis, which examines application code without execution, dynamic analysis allows observation of actual runtime behavior and interaction with system resources.

## Architecture Overview

The dynamic analysis subsystem in Androguard is implemented in the `pentest` package, which provides a Python interface to manage Frida sessions and script injection. The architecture relies on a bridge between the Python-based `Pentest` class and JavaScript-based Frida scripts.

### System Components Diagram

```mermaid
graph TD
    subgraph "Python Space (Host)"
        PT["Pentest Class [androguard/pentest/__init__.py]"]
        MQ["message_queue [queue.Queue]"]
        AMH["androguard_message_handler"]
        ADB["adb helper [androguard/pentest/adb.py]"]
    end

    subgraph "JavaScript Space (Target Device)"
        PKT["Packet Object [androguard/pentest/internal/utils.js]"]
        AGP["agPacket() / agSysPacket()"]
        UTIL["utils.js (Core Hooks)"]
        MODS["Instrumentation Modules"]
    end

    PT -- "1. attach_package() / spawn()" --> ADB
    ADB -- "2. Instrument" --> MODS
    MODS -- "3. send(json)" --> AMH
    AMH -- "4. put()" --> MQ
    PKT -- "Message Format" --> AMH
```

Sources: [androguard/pentest/__init__.py:24-37](), [androguard/pentest/__init__.py:93-125](), [androguard/pentest/internal/utils.js:35-84]()

## Core Components

### Pentest Class
The `Pentest` class is the main entry point for dynamic analysis. It manages the lifecycle of a Frida session, from device connection via `connect_default_usb()` to script orchestration.

*   **Session Management**: Handles attaching to PIDs or spawning packages with `attach_package` [androguard/pentest/__init__.py:93-125](). It enables spawn gating to catch child processes and handles various Frida events like `spawn-added` and `child-added` [androguard/pentest/__init__.py:104-112]().
*   **Script Loading**: Uses `load_scripts` to inject combined JS payloads into the target process [androguard/pentest/__init__.py:129-139](). The `read_scripts` method ensures `internal/utils.js` is always loaded first as a dependency [androguard/pentest/__init__.py:82-89]().
*   **Message Handling**: The `androguard_message_handler` parses incoming JSON from Frida and routes it to the `ag_session` or `message_queue` [androguard/pentest/__init__.py:144-255]().

### Communication Protocol
Communication between the device and host is performed via JSON message passing. Androguard defines specific message types in `internal/utils.js`:

| Message ID | Purpose | JS Constructor |
| :--- | :--- | :--- |
| `AG-EVENT` | Standard function hook data (args, return values) | `agPacket(source)` |
| `AG-SYSTEM` | System status or bypass notifications | `agSysPacket(source)` |
| `AG-BINDER` | Inter-process communication (IPC) data | `agBinderPacket(source, payload)` |

Sources: [androguard/pentest/internal/utils.js:49-84](), [androguard/pentest/__init__.py:154-219]()

## Instrumentation Modules

Androguard includes a library of pre-built Frida modules categorized by their analysis purpose. These are loaded into the `Pentest` session via `list_file_scripts`.

### Module Categories

*   **Security Bypasses**: Automated scripts to neutralize environment checks.
    *   **Anti-Debugging**: Bypasses root detection and debugger checks. For details, see [Anti-Debugging Bypasses](#7.2).
    *   **SSL Pinning**: Neutralizes certificate pinning in common libraries like OkHttp3, TrustKit, and standard `X509TrustManager` [androguard/pentest/modules/helpers/pinning/ssl.js:6-87](). For details, see [SSL Pinning Bypasses](#7.3).
*   **Data Interception**:
    *   **Cryptography**: Hooks `javax.crypto.Cipher` to extract keys, IVs, and plaintext.
    *   **Preferences**: Monitors `getSharedPreferences` to see how the app stores local data.
    *   **Native Code**: Tracks `java.lang.System.load` and `mapLibraryName` to identify native library usage [androguard/pentest/modules/code_loading/native.js:5-23]().
*   **Web & Network**:
    *   **WebViews**: Inspects `WebView` settings such as `JavaScriptEnabled` and `AllowFileAccess` [androguard/pentest/internal/utils.js:122-134]().
    *   **Keystore**: Monitors access to the Android Keystore system.

For a full list of available hooks, see [Additional Instrumentation Modules](#7.4).

## Memory Operations

Beyond instrumentation, the `Pentest` class provides memory-resident code extraction. The `dump` method is designed to scan the memory space of a running process for DEX headers, allowing the recovery of dynamically unpacked or downloaded code that may not be present in the original APK.

For detailed implementation of the Frida pipeline and Dynamic UI, see [Frida Integration](#7.1).

Sources: [androguard/pentest/__init__.py:24-140](), [androguard/pentest/internal/utils.js:1-134](), [androguard/pentest/modules/helpers/pinning/ssl.js:1-155](), [androguard/pentest/modules/code_loading/native.js:1-23]()

---

# Page: Frida Integration

# Frida Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [androguard/message.py](androguard/message.py)
- [androguard/pentest/__init__.py](androguard/pentest/__init__.py)
- [androguard/pentest/adb.py](androguard/pentest/adb.py)
- [androguard/pentest/internal/utils.js](androguard/pentest/internal/utils.js)
- [androguard/pentest/modules/code_loading/native.js](androguard/pentest/modules/code_loading/native.js)
- [androguard/pentest/modules/helpers/pinning/ssl.js](androguard/pentest/modules/helpers/pinning/ssl.js)
- [androguard/ui/__init__.py](androguard/ui/__init__.py)
- [androguard/ui/data_types.py](androguard/ui/data_types.py)

</details>



This page documents Androguard's integration with Frida for dynamic analysis of Android applications. Frida is a dynamic instrumentation toolkit that allows injecting custom scripts into running processes, making it powerful for runtime analysis of Android applications.

## 1. Integration Architecture

Androguard's Frida integration is implemented in the `pentest` module, which provides a bridge between Androguard's static analysis capabilities and Frida's dynamic instrumentation features.

### Architecture Overview

```mermaid
graph TD
    subgraph "Androguard Framework"
        [Pentest]
        [Session]
        [DynamicUI]
    end
    
    subgraph "Frida Framework"
        [FridaClient]
        [InternalJS]
        [ModuleJS]
    end
    
    subgraph "Android Device"
        [TargetApp]
        [FridaServer]
    end
    
    [Pentest] --> [FridaClient]
    [FridaClient] --> [FridaServer]
    [FridaServer] --> [TargetApp]
    [Pentest] --> [InternalJS]
    [Pentest] --> [ModuleJS]
    [InternalJS] --> [FridaServer]
    [Pentest] --> [Session]
    [Pentest] --> [DynamicUI]
```

Sources: `[androguard/pentest/__init__.py:24-38]()`, `[androguard/ui/__init__.py:55-71]()`

The `Pentest` class serves as the central component for Frida integration. It manages device connections, attaches to target applications, loads instrumentation scripts, and handles communication between Androguard and the injected Frida scripts via the `androguard_message_handler`.

## 2. Core Components

### 2.1 Pentest Class
The `Pentest` class provides the primary interface for Frida-based dynamic analysis, managing the lifecycle of the instrumentation session.

| Function | Description |
|---|---|
| `connect_default_usb()` | Connects to the device via Frida's `get_usb_device()` `[androguard/pentest/__init__.py:68-70]()`. |
| `attach_package()` | Enables spawn gating and attaches to a package name or PID `[androguard/pentest/__init__.py:93-126]()`. |
| `load_scripts()` | Creates and loads Frida scripts into the current session `[androguard/pentest/__init__.py:129-139]()`. |
| `run_frida()` | Resumes the process execution using `device.resume()` `[androguard/pentest/__init__.py:140-142]()`. |
| `disconnect()` | Unloads scripts and detaches from the Frida session `[androguard/pentest/__init__.py:42-61]()`. |

Sources: `[androguard/pentest/__init__.py:24-142]()`

### 2.2 Message Types and Handling
Androguard uses a structured messaging protocol to receive data from the injected JavaScript. Messages are categorized into three primary types defined in `androguard/message.py`.

```mermaid
classDiagram
    class Message {
        <<interface>>
    }
    class MessageEvent {
        +int index
        +str from_method
        +str to_method
        +dict params
        +str ret_value
    }
    class MessageSystem {
        +int index
        +str from_method
        +str to_method
        +dict params
        +str information
    }
    Message <|-- MessageEvent
    Message <|-- MessageSystem
```

Sources: `[androguard/message.py:1-25]()`

The `androguard_message_handler` processes these messages:
- **AG-EVENT**: Represents standard method hooks. It captures the call stack, parameters, and return values `[androguard/pentest/__init__.py:154-189]()`.
- **AG-SYSTEM**: Used for logging bypass installations (e.g., "TrustManager hooked") or internal errors `[androguard/pentest/__init__.py:190-219]()`.
- **AG-BINDER**: Specifically handles IPC/Binder transaction data `[androguard/pentest/__init__.py:220-244]()`.

## 3. Script Composition and Loading Pipeline

Androguard composes the final Frida script by concatenating internal utilities with user-selected modules.

1. **Internal Utils**: `androguard/pentest/internal/utils.js` is always loaded first. It defines the `Packet` prototype and helper functions like `agPacket`, `agSysPacket`, and `getStackTrace` `[androguard/pentest/internal/utils.js:15-84]()`.
2. **Composition**: The `read_scripts` method wraps the combined scripts in a `Java.perform(function () { ... });` block to ensure they execute within the Java VM context `[androguard/pentest/__init__.py:82-88]()`.
3. **Execution**: The script is created via `current_session.create_script()` and the `androguard_message_handler` is registered as the "message" callback `[androguard/pentest/__init__.py:132-134]()`.

Sources: `[androguard/pentest/__init__.py:72-88]()`, `[androguard/pentest/internal/utils.js:1-84]()`

## 4. Runtime Analysis Modules

### 4.1 Method Tracing
The `traceMethod` and `traceClass` functions in `utils.js` allow for dynamic hooking of Java methods. They automatically handle overloads and transmit arguments and return values back to Androguard via `agPacket` `[androguard/pentest/internal/utils.js:172-246]()`.

### 4.2 SSL Pinning Bypasses
Androguard includes a comprehensive suite of bypasses in `androguard/pentest/modules/helpers/pinning/ssl.js`.

| Module | Technique |
|---|---|
| `bypass_trustmanager_pinning` | Registers a custom `X509TrustManager` that accepts all certificates `[androguard/pentest/modules/helpers/pinning/ssl.js:6-37]()`. |
| `bypass_okhttp3_pinning` | Hooks `okhttp3.CertificatePinner.check` to return immediately `[androguard/pentest/modules/helpers/pinning/ssl.js:40-87]()`. |
| `bypass_trustmanagerimpl_pinning` | Hooks `checkTrustedRecursive` in `conscrypt.TrustManagerImpl` `[androguard/pentest/modules/helpers/pinning/ssl.js:115-140]()`. |

Sources: `[androguard/pentest/modules/helpers/pinning/ssl.js:1-153]()`

## 5. DynamicUI Terminal Interface

Androguard provides a `DynamicUI` class built on `prompt_toolkit` to visualize runtime events in real-time.

- **Data Flow**: Messages received in `androguard_message_handler` are put into a `message_queue` `[androguard/pentest/__init__.py:172-180]()`. The `DynamicUI` consumes this queue to populate its `all_transactions` list `[androguard/ui/__init__.py:60-64]()`.
- **Interface Components**:
    - `TransactionFrame`: Displays a table of intercepted calls `[androguard/ui/__init__.py:64]()`.
    - `DetailsFrame`: Shows expanded details for the selected transaction `[androguard/ui/__init__.py:66]()`.
    - `FiltersPanel`: Allows users to filter transactions by method name or parameters `[androguard/ui/__init__.py:68]()`.

Sources: `[androguard/ui/__init__.py:55-110]()`, `[androguard/ui/data_types.py:6-58]()`

## 6. ADB Helper Module
The `androguard.pentest.adb` module provides a thin wrapper around the `adb` command-line tool using `subprocess.run`. This is used for device-level operations like installing APKs `[androguard/pentest/adb.py:6-8]()`.

Sources: `[androguard/pentest/adb.py:1-8]()`, `[androguard/pentest/__init__.py:90-91]()`

---

# Page: Anti-Debugging Bypasses

# Anti-Debugging Bypasses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/pentest/modules/helpers/antidebug/binaries.js](androguard/pentest/modules/helpers/antidebug/binaries.js)
- [androguard/pentest/modules/helpers/antidebug/debug.js](androguard/pentest/modules/helpers/antidebug/debug.js)
- [androguard/pentest/modules/helpers/antidebug/environment.js](androguard/pentest/modules/helpers/antidebug/environment.js)
- [androguard/pentest/modules/helpers/antidebug/package.js](androguard/pentest/modules/helpers/antidebug/package.js)
- [androguard/pentest/modules/helpers/antidebug/process.js](androguard/pentest/modules/helpers/antidebug/process.js)

</details>



## Purpose and Scope

This document explains the anti-debugging bypass capabilities in Androguard, which enable security researchers to analyze Android applications that implement anti-debugging techniques. Using Frida-based dynamic instrumentation, Androguard can bypass various methods that applications use to detect debugging, rooting, or analysis environments.

For information about Frida integration within Androguard, see [7.1 Frida Integration](). For SSL pinning bypass techniques, see [7.3 SSL Pinning Bypasses]().

## Overview of Anti-Debugging in Android Applications

Anti-debugging techniques are commonly used in Android applications to prevent analysis, specifically in security-sensitive apps or malware. These techniques detect when an application is being debugged, running on a rooted device, or being analyzed, and can trigger defensive behaviors such as terminating the app or hiding sensitive functionality.

### Anti-Debugging Technique Mapping
```mermaid
graph TD
    subgraph "Android Anti-Debugging Techniques"
        A["Binary Detection"] --> |"Checks for"|A1["su, busybox, magisk"]
        B["Environment Detection"] --> |"Checks for"|B1["ro.debuggable, test-keys"]
        C["Process Detection"] --> |"Monitors"|C1["Runtime.exec, system()"]
        D["Package Detection"] --> |"Looks for"|D1["com.topjohnwu.magisk, eu.chainfire.supersu"]
        E["Debug API Detection"] --> |"Calls"|E1["isDebuggerConnected()"]
    end
```
Sources: [androguard/pentest/modules/helpers/antidebug/binaries.js:6-6](), [androguard/pentest/modules/helpers/antidebug/environment.js:45-50](), [androguard/pentest/modules/helpers/antidebug/process.js:5-6](), [androguard/pentest/modules/helpers/antidebug/package.js:7-59](), [androguard/pentest/modules/helpers/antidebug/debug.js:5-10]()

## Anti-Debugging Bypass Architecture

Androguard's anti-debugging bypass system uses Frida to intercept and modify function calls that applications use to detect debugging. The system is implemented as part of the `Pentest` module and leverages JavaScript scripts that are injected into the target application.

### Code Entity Relationship
```mermaid
graph TD
    subgraph "Androguard Anti-Debugging Module"
        Pentest["class Pentest"] --> |"Loads"| Scripts["Frida JS Modules"]
        
        Scripts --> Binaries["binaries.js (File/fopen hooks)"]
        Scripts --> Environment["environment.js (Settings/Prop hooks)"]
        Scripts --> Process["process.js (Exec/System hooks)"]
        Scripts --> Package["package.js (PackageManager hooks)"]
        Scripts --> Debug["debug.js (Debug API hooks)"]
        
        Binaries --> agPacket["agPacket() (Telemetry)"]
        Binaries --> agSysPacket["agSysPacket() (Bypass Notification)"]
    end
    
    subgraph "Target Application Hook Points"
        JavaFile["java.io.File.exists"] -.-> Binaries
        SysProp["android.os.SystemProperties.get"] -.-> Environment
        ProcExec["java.lang.Runtime.exec"] -.-> Process
        PkgMgr["android.app.ApplicationPackageManager.getPackageInfo"] -.-> Package
    end
```
Sources: [androguard/pentest/modules/helpers/antidebug/binaries.js:8-10](), [androguard/pentest/modules/helpers/antidebug/environment.js:58-91](), [androguard/pentest/modules/helpers/antidebug/process.js:120-130](), [androguard/pentest/modules/helpers/antidebug/package.js:5-61]()

## Types of Anti-Debugging Bypass Techniques

### 1. Binary-Based Bypass (`binaries.js`)

This module intercepts calls that check for the presence of root-related binaries such as `su`, `busybox`, `magisk`, and various `Superuser.apk` variants [androguard/pentest/modules/helpers/antidebug/binaries.js:6-6]().

*   **Java Hook**: It overrides `java.io.File.exists` [androguard/pentest/modules/helpers/antidebug/binaries.js:10-21](). If the file name matches a root binary in the `RootBinaries` array, it returns `false` and sends an `agSysPacket` with the `bypass` command.
*   **Native Hook**: It attaches to `libc.so` `fopen` using `Interceptor.attach` [androguard/pentest/modules/helpers/antidebug/binaries.js:44-63](). If the path contains a root binary, it redirects the path to `/notexists` by writing to memory via `Memory.writeUtf8String`.

### 2. Environment-Based Bypass (`environment.js`)

Targets system-level properties and settings used to identify emulators or rooted environments.

*   **Settings Hook**: Hooks `android.provider.Settings$Secure.getInt` [androguard/pentest/modules/helpers/antidebug/environment.js:12-27](). If the parameter is `development_settings_enabled` or `adb_enabled`, it returns `0`.
*   **System Properties**: Overrides `android.os.SystemProperties.get` to return fake values for `ro.build.selinux` ("0"), `ro.debuggable` ("0"), `service.adb.root` ("0"), and `ro.secure` ("1") [androguard/pentest/modules/helpers/antidebug/environment.js:45-107]().
*   **Build Tags**: Hooks `java.lang.String.contains` to return `false` when checking for `test-keys` [androguard/pentest/modules/helpers/antidebug/environment.js:91-97]().
*   **Hardware Security**: Forces `android.security.keystore.KeyInfo.isInsideSecureHardware` to return `true` [androguard/pentest/modules/helpers/antidebug/environment.js:84-89]().
*   **Property File Inspection**: Hooks `java.io.BufferedReader.readLine` to sanitize strings like `ro.build.tags=test-keys` into `release-keys` and replaces occurrences of "frida" with random numbers [androguard/pentest/modules/helpers/antidebug/environment.js:29-43, 109-123]().

### 3. Process-Based Bypass (`process.js`)

Intercepts process execution commands that applications use to run shell checks for root access or system status.

| Class/Function | Logic |
| :--- | :--- |
| `java.lang.ProcessManager` | Hooks `exec` overloads to replace commands like `su`, `mount`, or `getprop` with a `fakeCmd` string or `grep` [androguard/pentest/modules/helpers/antidebug/process.js:28-69](). |
| `java.lang.Runtime.exec` | Hooks all major overloads to identify and replace sensitive shell commands [androguard/pentest/modules/helpers/antidebug/process.js:120-180](). |
| `java.lang.ProcessBuilder` | Hooks `start()` to modify the command list before the process is spawned [androguard/pentest/modules/helpers/antidebug/process.js:91-117](). |
| `libc.so system` | Intercepts native `system()` calls to rewrite the command string in memory to `grep` or a `fakeCmd` [androguard/pentest/modules/helpers/antidebug/process.js:72-88](). |

### 4. Package-Based Bypass (`package.js`)

Prevents apps from detecting root management apps (Magisk, SuperSU, Lucky Patcher) or Xposed installers by querying the `PackageManager`.

The script defines a `RootPackages` array containing over 50 package names [androguard/pentest/modules/helpers/antidebug/package.js:7-59](). It hooks `android.app.ApplicationPackageManager.getPackageInfo` overloads [androguard/pentest/modules/helpers/antidebug/package.js:61-84](). If a sensitive package is queried, it replaces the package name with a fake string (`set.package.name.to.a.fake.one...`), causing the call to fail or return irrelevant data.

### 5. Debug API Detection Bypass (`debug.js`)

A targeted bypass for the standard Android debug API. It hooks `android.os.Debug.isDebuggerConnected` and forces it to return `false` [androguard/pentest/modules/helpers/antidebug/debug.js:5-10]().

## Implementation Details

### Communication and Telemetry
The bypass modules use helper functions to communicate with the Python `Pentest` instance:
*   `agPacket(data)`: Used for general logging of intercepted calls, such as file paths accessed or commands executed [androguard/pentest/modules/helpers/antidebug/binaries.js:24-26]().
*   `agSysPacket(data)`: Specifically used to signal that a bypass logic was triggered (e.g., `information: "bypass"`) [androguard/pentest/modules/helpers/antidebug/binaries.js:16-17]().

### Runtime Class Enumeration
Several modules (`environment.js`, `process.js`) use `Java.enumerateLoadedClassesSync()` to check if specific internal classes like `java.lang.ProcessManager` or `android.security.keystore.KeyInfo` are available before attempting to hook them, ensuring compatibility across different Android versions [androguard/pentest/modules/helpers/antidebug/environment.js:64-72](), [androguard/pentest/modules/helpers/antidebug/process.js:8-16]().

Sources: [androguard/pentest/modules/helpers/antidebug/binaries.js:1-63](), [androguard/pentest/modules/helpers/antidebug/environment.js:1-124](), [androguard/pentest/modules/helpers/antidebug/process.js:1-180](), [androguard/pentest/modules/helpers/antidebug/package.js:1-84](), [androguard/pentest/modules/helpers/antidebug/debug.js:1-10]()

---

# Page: SSL Pinning Bypasses

# SSL Pinning Bypasses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [androguard/pentest/__init__.py](androguard/pentest/__init__.py)
- [androguard/pentest/modules/code_loading/native.js](androguard/pentest/modules/code_loading/native.js)
- [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v7a.js](androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v7a.js)
- [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js](androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js)
- [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_x86_64.js](androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_x86_64.js)
- [androguard/pentest/modules/helpers/pinning/ssl.js](androguard/pentest/modules/helpers/pinning/ssl.js)
- [androguard/pentest/modules/http_communications/uri.js](androguard/pentest/modules/http_communications/uri.js)

</details>



## Purpose and Scope

This document details the SSL pinning bypass capabilities within Androguard's dynamic analysis module. SSL pinning is a security technique used by mobile applications to prevent man-in-the-middle attacks by hardcoding certificate information. For security researchers and pentesters, bypassing SSL pinning is often necessary to analyze encrypted network traffic. Androguard provides comprehensive SSL pinning bypass functionality through Frida integration for various SSL pinning implementations, including TrustManagers, library-specific pinners (OkHttp, TrustKit), and cross-platform frameworks like Flutter.

For more information about other dynamic analysis capabilities, see [Dynamic Analysis](#7) and [Frida Integration](#7.1).

## System Overview

Androguard's SSL pinning bypass system is part of the dynamic analysis module that leverages Frida to inject JavaScript into target applications. The system consists of several components working together to detect and bypass various SSL pinning implementations.

### Component Relationship Diagram
```mermaid
graph TD
    A["Pentest Class"] -- "load_scripts()" --> B["androguard/pentest/__init__.py"]
    B -- "Injects" --> C["ssl.js"]
    B -- "Injects" --> D["Flutter Bypass Modules"]
    
    subgraph "JavaScript Layer (Frida)"
        C -- "Hooks" --> E["javax.net.ssl.X509TrustManager"]
        C -- "Hooks" --> F["okhttp3.CertificatePinner"]
        C -- "Hooks" --> G["com.android.org.conscrypt.TrustManagerImpl"]
        D -- "Memory.scan()" --> H["libflutter.so"]
    end
    
    subgraph "Communication"
        C -- "agSysPacket()" --> I["androguard_message_handler"]
        I -- "insert_event()" --> J["ag_session (SQLite)"]
    end
```
Sources: [androguard/pentest/__init__.py:24-35](), [androguard/pentest/modules/helpers/pinning/ssl.js:1-10](), [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js:7-15]()

## SSL Pinning Bypass Architecture

The bypass system injects JavaScript into the target application to hook certificate validation functions. When triggered, the hooks prevent SSL pinning checks from failing by returning success values or empty lists of trusted anchors regardless of certificate validation status.

### Instrumentation Sequence
```mermaid
sequenceDiagram
    participant P as "Pentest (Python)"
    participant F as "Frida Agent (JS)"
    participant A as "Android API / Library"
    
    P->>F: load_scripts(['.../ssl.js'])
    F->>A: Java.use('javax.net.ssl.X509TrustManager')
    F->>A: Java.registerClass('dev.asd.test.TrustManager')
    A-->>F: SSLContext.init() called by App
    F->>F: Implementation Override
    F->>P: agSysPacket({information: "trustmanager pinning"})
    F->>A: SSLContext_init.call(this, keyManager, [CustomTrustManager], ...)
```
Sources: [androguard/pentest/__init__.py:129-136](), [androguard/pentest/modules/helpers/pinning/ssl.js:6-37](), [androguard/pentest/modules/helpers/pinning/ssl.js:115-140]()

## Supported Bypass Methods

Androguard includes bypass mechanisms for numerous SSL pinning implementations. Each method targets specific SSL pinning techniques used by different libraries and frameworks.

| Category | Target Systems | Implementation Strategy |
|----------|---------------|-------------------------|
| **Core Android** | `javax.net.ssl.X509TrustManager` | Registers a custom `dev.asd.test.TrustManager` that returns empty for `getAcceptedIssuers` [androguard/pentest/modules/helpers/pinning/ssl.js:6-20](). |
| **Conscrypt** | `com.android.org.conscrypt.TrustManagerImpl` | Hooks `checkTrustedRecursive` to return a new `ArrayList` and `verifyChain` to return the `untrustedChain` directly [androguard/pentest/modules/helpers/pinning/ssl.js:115-140](). |
| **OkHTTPv3** | `okhttp3.CertificatePinner` | Hooks multiple overloads of `check` and `check$okhttp` to return immediately without throwing exceptions [androguard/pentest/modules/helpers/pinning/ssl.js:40-86](). |
| **TrustKit** | `com.datatheorem.android.trustkit.pinning.OkHostnameVerifier` | Hooks `verify` to return `true` and `checkServerTrusted` in `PinningTrustManager` to return nothing [androguard/pentest/modules/helpers/pinning/ssl.js:89-113](). |
| **Flutter** | `libflutter.so` | Uses `Memory.scan` to find `ssl_crypto_x509_session_verify_cert_chain` and forces a `0x1` (true) return value [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js:7-27](). |
| **Dynamic Patching** | `SSLPeerUnverifiedException` | Hooks the constructor of the exception to identify the calling method and dynamically patch it to return `true` or `null` [androguard/pentest/modules/helpers/pinning/ssl.js:483-563](). |

Sources: [androguard/pentest/modules/helpers/pinning/ssl.js:6-140](), [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js:7-36]()

## Flutter Certificate Chain Bypass

Flutter applications do not use the standard Android Java TrustManager. Instead, they bundle `libflutter.so` which contains its own SSL implementation (BoringSSL). Androguard handles this by scanning the native library's memory for specific byte patterns corresponding to the certificate verification function.

*   **Architectures Supported**: v7a, v8a (ARM64), and x86_64.
*   **Mechanism**: The script uses `Process.findModuleByName("libflutter.so")` [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js:8]() and `Memory.scan` with a hardcoded signature [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js:10-11]().
*   **Action**: Upon a match, `Interceptor.attach` is used to force `retval.replace(0x1)` in the `onLeave` callback [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js:24]().

Sources: [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v8a.js:1-47](), [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_v7a.js:1-46](), [androguard/pentest/modules/framework/flutter/disable_cert_chain_bypass_x86_64.js:1-47]()

## Dynamic SSLPeerUnverifiedException Patcher

For unknown or obfuscated libraries, Androguard employs a "catch-and-patch" strategy. It hooks `javax.net.ssl.SSLPeerUnverifiedException` [androguard/pentest/modules/helpers/pinning/ssl.js:486]().

When the exception is instantiated:
1.  It captures the stack trace using `Thread.currentThread().getStackTrace()` [androguard/pentest/modules/helpers/pinning/ssl.js:490]().
2.  It identifies the class and method that triggered the exception.
3.  It attempts to hook that method and force it to return a value that satisfies the caller (e.g., `true` for boolean checks or an empty list for chain checks) [androguard/pentest/modules/helpers/pinning/ssl.js:520-560]().

Sources: [androguard/pentest/modules/helpers/pinning/ssl.js:483-563]()

## Network Visibility Integration

Bypassing pinning is often a precursor to URI inspection. Androguard includes modules to log all URI and URL constructions, even if pinning is active. It hooks:
*   `java.net.URI` constructor [androguard/pentest/modules/http_communications/uri.js:6-9]().
*   `java.net.URL` constructor [androguard/pentest/modules/http_communications/uri.js:15-17]().
*   `okhttp3.Request$Builder.build()` [androguard/pentest/modules/http_communications/uri.js:34-37]().

These hooks use `agPacket({url: url})` to send the intercepted traffic metadata back to the `Pentest` class handler [androguard/pentest/modules/http_communications/uri.js:11]().

Sources: [androguard/pentest/modules/http_communications/uri.js:1-51](), [androguard/pentest/__init__.py:144-155]()

## Data Flow and Logging

All bypass activities are reported back to the Python `Pentest` instance via Frida's `send()` function.

1.  **JavaScript Side**: Functions like `agSysPacket` (defined in `internal/utils.js`) wrap data in a JSON object with an `id: "AG-SYSTEM"` [androguard/pentest/modules/helpers/pinning/ssl.js:30]().
2.  **Python Side**: The `androguard_message_handler` receives the message [androguard/pentest/__init__.py:144]().
3.  **Persistence**: If the message ID is `AG-EVENT` or `AG-SYSTEM`, the handler extracts the `stacktrace`, `timestamp`, and `params`, then calls `self.ag_session.insert_event()` to store the bypass trigger in the session database [androguard/pentest/__init__.py:154-186]().

Sources: [androguard/pentest/__init__.py:144-218](), [androguard/pentest/modules/helpers/pinning/ssl.js:30-33]()

---

# Page: Additional Instrumentation Modules

# Additional Instrumentation Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/pentest/modules/code_loading/dex.js](androguard/pentest/modules/code_loading/dex.js)
- [androguard/pentest/modules/code_loading/dyndex.js](androguard/pentest/modules/code_loading/dyndex.js)
- [androguard/pentest/modules/code_loading/load_class.js](androguard/pentest/modules/code_loading/load_class.js)
- [androguard/pentest/modules/compression/gzip.js](androguard/pentest/modules/compression/gzip.js)
- [androguard/pentest/modules/encoding/base64.js](androguard/pentest/modules/encoding/base64.js)
- [androguard/pentest/modules/encryption/cipher.js](androguard/pentest/modules/encryption/cipher.js)
- [androguard/pentest/modules/encryption/keystore.js](androguard/pentest/modules/encryption/keystore.js)
- [androguard/pentest/modules/file_system/shared_preferences.js](androguard/pentest/modules/file_system/shared_preferences.js)
- [androguard/pentest/modules/framework/cordova.js](androguard/pentest/modules/framework/cordova.js)
- [androguard/pentest/modules/helpers/dump/dexdump.js](androguard/pentest/modules/helpers/dump/dexdump.js)
- [androguard/pentest/modules/ipc/ipc.js](androguard/pentest/modules/ipc/ipc.js)
- [androguard/pentest/modules/preferences/preferences.js](androguard/pentest/modules/preferences/preferences.js)
- [androguard/pentest/modules/sockets/sockets.js](androguard/pentest/modules/sockets/sockets.js)
- [androguard/pentest/modules/webviews/webviews.js](androguard/pentest/modules/webviews/webviews.js)

</details>



This section documents the auxiliary Frida instrumentation modules provided by Androguard. These modules extend the core dynamic analysis capabilities by monitoring specific Android subsystems, including encryption, IPC, WebViews, and dynamic code loading.

## Overview
The additional instrumentation modules are written in JavaScript and injected into the target process via Frida. They utilize a standardized `agPacket` function to send structured JSON data back to the Androguard Python host, which is then processed and displayed in the `DynamicUI`. Most of these modules are adapted from the Medusa project to fit Androguard's packet format.

## Encryption and Keystore Monitoring
Androguard monitors cryptographic operations by hooking the `javax.crypto.Cipher` and `java.security.KeyStore` classes.

### Cipher Hooks
The `cipher.js` module tracks symmetric and asymmetric encryption/decryption routines. It captures the algorithm name, the operation mode (Encrypt vs. Decrypt), and the raw key material.

*   **Initialization**: Hooks `Cipher.init` overloads to extract the `Key` and `AlgorithmParameterSpec` (often containing the IV) [androguard/pentest/modules/encryption/cipher.js:7-70]().
*   **Data Processing**: Hooks `Cipher.doFinal` to capture both the input plaintext/ciphertext and the resulting output [androguard/pentest/modules/encryption/cipher.js:74-142]().

### Keystore Hooks
The `keystore.js` module monitors access to the Android Keystore system, which is used for storing sensitive cryptographic keys.

*   **Alias Tracking**: Monitors `KeyStore.containsAlias` to see which keys the application is checking for [androguard/pentest/modules/encryption/keystore.js:7-17]().
*   **Key Retrieval**: Hooks `KeyStore.getKey` to intercept the alias, the password used to protect the key, and the resulting encoded key material [androguard/pentest/modules/encryption/keystore.js:19-33]().
*   **Store Loading**: Hooks `KeyStore.load` to capture the raw certificate or keystore data from an `InputStream` [androguard/pentest/modules/encryption/keystore.js:35-57]().

| File | Class Hooked | Purpose |
| :--- | :--- | :--- |
| `cipher.js` | `javax.crypto.Cipher` | Captures keys, IVs, and plaintext/ciphertext. |
| `keystore.js` | `java.security.KeyStore` | Monitors key access, aliases, and passwords. |

**Sources:** [androguard/pentest/modules/encryption/cipher.js:1-142](), [androguard/pentest/modules/encryption/keystore.js:1-57]()

## IPC and Component Monitoring
The `ipc.js` module monitors Inter-Process Communication (IPC) by hooking `Activity` lifecycle methods and `ContextWrapper` intent-sending functions.

### Activity Lifecycle and Intents
*   **Activity Creation**: Hooks `onCreate` to identify the component being started and the calling activity [androguard/pentest/modules/ipc/ipc.js:11-20]().
*   **Starting Activities**: Hooks `startActivity` and `startActivityForResult` to capture the `Intent` being sent [androguard/pentest/modules/ipc/ipc.js:32-45]().
*   **Results**: Hooks `setResult` to track the data returned to the caller [androguard/pentest/modules/ipc/ipc.js:22-30]().

### Broadcasts and Services
The module hooks `ContextWrapper` to monitor background communications:
*   **Broadcasts**: Tracks `sendBroadcast`, `sendStickyBroadcast`, and `registerReceiver` to map broadcast listeners and filters [androguard/pentest/modules/ipc/ipc.js:48-64, 81-103]().
*   **Services**: Monitors `startService` and `stopService` to identify background tasks [androguard/pentest/modules/ipc/ipc.js:68-79]().

**Sources:** [androguard/pentest/modules/ipc/ipc.js:1-103]()

## WebView Inspection
The `webviews.js` module provides deep visibility into `android.webkit.WebView` instances, which are common vectors for XSS and local file access vulnerabilities.

### WebView Security Settings
It hooks `android.webkit.WebSettings` to detect insecure configurations:
*   `setAllowFileAccess` / `setAllowContentAccess` [androguard/pentest/modules/webviews/webviews.js:8-17]()
*   `setJavaScriptEnabled` [androguard/pentest/modules/webviews/webviews.js:28-31]()
*   `setAllowUniversalAccessFromFileURLs` [androguard/pentest/modules/webviews/webviews.js:23-27]()

### Navigation and JS Bridges
*   **URL Tracking**: Hooks `loadUrl`, `postUrl`, and `getUrl` to see where the WebView is navigating [androguard/pentest/modules/webviews/webviews.js:56-89]().
*   **JS Interface**: Hooks `addJavascriptInterface` to identify Java objects exposed to the JavaScript environment [androguard/pentest/modules/webviews/webviews.js:39-42]().
*   **Execution**: Hooks `evaluateJavascript` to see scripts injected into the page [androguard/pentest/modules/webviews/webviews.js:45-48]().

**Sources:** [androguard/pentest/modules/webviews/webviews.js:1-99]()

## Dynamic Code Loading (DEX)
These modules track the execution of code that is not part of the primary APK, a common technique for packers and malware.

### Class Loading
The `load_class.js` module hooks `java.lang.ClassLoader.loadClass`. To reduce noise, it filters out standard Android and Google libraries (e.g., `android.*`, `java.*`) and only reports application-specific classes being loaded dynamically [androguard/pentest/modules/code_loading/load_class.js:5-21]().

### DEX Extraction
The `dyndex.js` module identifies when new DEX files are loaded into the runtime:
*   **File-based Loading**: Hooks `DexClassLoader`, `PathClassLoader`, and `DelegateLastClassLoader`. When a file path is detected, the module attempts to copy the DEX file to the app's internal storage for retrieval (dumping) [androguard/pentest/modules/code_loading/dyndex.js:37-73]().
*   **Memory-based Loading**: Hooks `InMemoryDexClassLoader` to capture DEX files loaded directly from `ByteBuffer` objects, writing the byte array to a local file [androguard/pentest/modules/code_loading/dyndex.js:75-103]().

### Data Flow: Dynamic DEX Extraction
```mermaid
graph TD
    A["Target App"] -- "calls" --> B["dalvik.system.DexClassLoader"]
    A -- "calls" --> C["dalvik.system.InMemoryDexClassLoader"]
    
    subgraph "dyndex.js Hooks"
        B -- "intercept filename" --> D["dump(filename)"]
        C -- "intercept ByteBuffer" --> E["Write Uint8Array to File"]
    end
    
    D -- "transferTo()" --> F["App Internal Storage (/data/data/...)"]
    E -- "f.write()" --> F
    F -- "Reported via" --> G["console.log / agPacket"]
```
**Sources:** [androguard/pentest/modules/code_loading/dyndex.js:1-103](), [androguard/pentest/modules/code_loading/load_class.js:1-21]()

## Storage and Utilities
### Shared Preferences
Androguard monitors local key-value storage via two modules:
1.  `preferences.js`: Hooks `ContextWrapper.getSharedPreferences` to identify which preference files are opened [androguard/pentest/modules/preferences/preferences.js:7-14]().
2.  `shared_preferences.js`: Hooks `SharedPreferencesImpl` and its `EditorImpl` to track specific `get` and `put` operations (e.g., `getString`, `putInt`), providing visibility into stored configuration and session tokens [androguard/pentest/modules/file_system/shared_preferences.js:5-83]().

### Encoding and Compression
*   **Base64**: Hooks `android.util.Base64` (`encode`, `decode`, `encodeToString`) to reveal data before it is obfuscated or after it is decoded [androguard/pentest/modules/encoding/base64.js:5-29]().
*   **GZIP**: Hooks `GZIPInputStream.read` and `GZIPOutputStream.write` to capture compressed traffic or file contents in plaintext [androguard/pentest/modules/compression/gzip.js:5-32]().

### Frameworks: Cordova
For hybrid applications, `cordova.js` hooks `org.apache.cordova.PluginManager.instantiatePlugin` to identify which native plugins the Cordova framework is initializing [androguard/pentest/modules/framework/cordova.js:5-12]().

## Network and Sockets
The `sockets.js` module tracks low-level network activity by hooking `java.net.Socket`.

*   **Socket Creation**: Hooks multiple overloads of the `Socket` constructor (`$init`) to capture destination hostnames and ports [androguard/pentest/modules/sockets/sockets.js:7-40]().
*   **Connection**: Monitors `socket.connect` and `socket.bind` [androguard/pentest/modules/sockets/sockets.js:42-57]().
*   **WebSockets**: If the `org.java_websocket.client.WebSocketClient` class is present, it hooks the constructor and the `send` method to monitor WebSocket URIs and transmitted data [androguard/pentest/modules/sockets/sockets.js:78-119]().

### System Mapping: Code to Network Entities
```mermaid
graph LR
    subgraph "Java API Space"
        JSOCK["java.net.Socket"]
        JWS["org.java_websocket.client.WebSocketClient"]
    end

    subgraph "Instrumentation (sockets.js)"
        S_INIT["$init.overloads"]
        S_CONN["connect.overload"]
        W_SEND["send.overloads"]
    end

    JSOCK -- "hooks" --> S_INIT
    JSOCK -- "hooks" --> S_CONN
    JWS -- "hooks" --> W_SEND

    S_INIT -- "extracts" --> H["Hostname/Port"]
    S_CONN -- "extracts" --> E["Endpoint String"]
    W_SEND -- "extracts" --> D["Payload Data"]

    H & E & D -- "agPacket()" --> UI["Androguard DynamicUI"]
```
**Sources:** [androguard/pentest/modules/sockets/sockets.js:1-119](), [androguard/pentest/modules/file_system/shared_preferences.js:1-83](), [androguard/pentest/modules/encoding/base64.js:1-29]()

---

# Page: Testing Androguard

# Testing Androguard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/data/APK/Annotation_classes.dex](tests/data/APK/Annotation_classes.dex)
- [tests/data/APK/FillArrays.dex](tests/data/APK/FillArrays.dex)
- [tests/data/APK/StringTests.dex](tests/data/APK/StringTests.dex)
- [tests/data/APK/Test.dex](tests/data/APK/Test.dex)
- [tests/parse_dex.py](tests/parse_dex.py)
- [tests/test_analysis.py](tests/test_analysis.py)
- [tests/test_annotations.py](tests/test_annotations.py)
- [tests/test_arsc.py](tests/test_arsc.py)
- [tests/test_axml.py](tests/test_axml.py)
- [tests/test_cli_decompile.py](tests/test_cli_decompile.py)
- [tests/test_decompiler.py](tests/test_decompiler.py)
- [tests/test_decompiler_dataflow.py](tests/test_decompiler_dataflow.py)
- [tests/test_decompiler_dominator.py](tests/test_decompiler_dominator.py)
- [tests/test_decompiler_rpo.py](tests/test_decompiler_rpo.py)
- [tests/test_dex.py](tests/test_dex.py)
- [tests/test_dexcodeparsing.py](tests/test_dexcodeparsing.py)
- [tests/test_loadorder.py](tests/test_loadorder.py)
- [tests/test_misc.py](tests/test_misc.py)
- [tests/test_rename.py](tests/test_rename.py)
- [tests/test_strings.py](tests/test_strings.py)
- [tests/test_types.py](tests/test_types.py)

</details>



This document provides comprehensive information about Androguard's test suite, including how to run tests, understand test organization, and extend the test framework. For details on the infrastructure, see [Test Infrastructure and Data](#8.1). For a walkthrough of specific test files, see [Key Test Modules](#8.2).

## Purpose and Overview

The Androguard test suite serves several critical purposes:

1. Verify correctness of Androguard's core functionality.
2. Prevent regression errors when making changes.
3. Document expected behavior of APIs.
4. Provide examples of how to use Androguard components.

The test suite uses Python's built-in `unittest` framework and contains tests for all major Androguard components: APK parsing, DEX analysis, Android XML processing, resource handling, and decompilation.

### Test Architecture Overview

The following diagram maps high-level test categories to the primary code entities they validate.

**Test Category to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test Suite Space"
        APKTest["APKTest (tests/test_apk.py)"]
        VMClassTest["VMClassTest (tests/test_dex.py)"]
        AnalysisTest["AnalysisTest (tests/test_analysis.py)"]
        AXMLTest["AXMLTest (tests/test_axml.py)"]
        ARSCTest["ARSCTest (tests/test_arsc.py)"]
        DecompilerTest["DecompilerTest (tests/test_decompiler.py)"]
    end
    
    subgraph "Code Entity Space"
        APK_Class["APK Class (androguard/core/apk/__init__.py)"]
        DEX_Class["DEX Class (androguard/core/dex.py)"]
        Analysis_Class["Analysis Class (androguard/core/analysis/analysis.py)"]
        AXML_Parser["AXMLParser (androguard/core/axml/__init__.py)"]
        ARSC_Parser["ARSCParser (androguard/core/axml/__init__.py)"]
        DAD_Decompiler["DvClass/DvMethod (androguard/decompiler/decompile.py)"]
    end
    
    APKTest -- "validates" --> APK_Class
    VMClassTest -- "validates" --> DEX_Class
    AnalysisTest -- "validates" --> Analysis_Class
    AXMLTest -- "validates" --> AXML_Parser
    ARSCTest -- "validates" --> ARSC_Parser
    DecompilerTest -- "validates" --> DAD_Decompiler
```

Sources: [tests/test_dex.py:6-21](), [tests/test_axml.py:6-91](), [tests/test_analysis.py:5-13](), [tests/test_decompiler.py:5-11]()

## Test Directory Structure

The Androguard test suite is organized in a conventional Python unit test structure. The main test directory contains Python test files and a `data` subdirectory with test fixtures.

```mermaid
graph TD
    TestsDir["tests/"]
    TestFiles["Test Files (.py)"]
    DataDir["data/"]
    
    TestsDir --> TestFiles
    TestsDir --> DataDir
    
    DataDir --> APKDir["APK/"]
    DataDir --> AXMLDir["AXML/"]
    
    TestFiles --> TestAPK["test_apk.py"]
    TestFiles --> TestDEX["test_dex.py"]
    TestFiles --> TestAXML["test_axml.py"]
    TestFiles --> TestAnalysis["test_analysis.py"]
    TestFiles --> TestARSC["test_arsc.py"]
    TestFiles --> TestDecompiler["test_decompiler.py"]
    TestFiles --> OtherTests["Other test files..."]
    
    APKDir --> SampleAPKs["Sample APK files"]
    APKDir --> DEXFiles["DEX files"]
    APKDir --> CertFiles["Certificate files"]
    
    AXMLDir --> ManifestFiles["AndroidManifest.xml files"]
    AXMLDir --> LayoutFiles["Layout XML files"]
```

Sources: [tests/test_dex.py:9-25](), [tests/test_axml.py:10](), [tests/test_analysis.py:10-15](), [tests/test_decompiler.py:8-13]()

## Running Tests

### Basic Test Execution

To run the entire test suite:

```bash
python -m unittest discover -s tests
```

To run a specific test file:

```bash
python -m unittest tests.test_apk
```

### CI Workflows
Androguard utilizes GitHub Actions for continuous integration. The workflows are defined in the `.github/workflows/` directory:
- `tests.yml`: Runs the test suite across different Python versions and platforms upon every push or pull request.
- `tests_mac_arm.yml`: Specialized testing for macOS ARM environments.
- `pythonpublish.yml`: Handles automated publishing to PyPI.
- `build_documentation.yml`: Manages MkDocs documentation builds.

Sources: [.github/workflows/tests.yml:1-1](), [.github/workflows/pythonpublish.yml:1-1](), [.github/workflows/build_documentation.yml:1-1]()

## Key Test Components

### APK Tests
The APK tests verify the functionality of Androguard's `APK` class. These tests cover signature verification (v1, v2, v3, v3.1), manifest parsing, and certificate handling. For details, see [Key Test Modules](#8.2).

### DEX Tests
The DEX tests verify the functionality of Androguard's `DEX` class [androguard/core/dex.py:1-1]().
- **testVMClass**: Validates counts of `ClassDefItems`, `StringDataItems`, `FieldIdItems`, and `MethodIdItems` [tests/test_dex.py:27-60]().
- **testAccessflags**: Ensures class, method, and field access flags (e.g., `public`, `static`, `constructor`) are correctly parsed [tests/test_dex.py:61-173]().
- **testInstructions**: Iterates through Dalvik opcodes to ensure `DALVIK_OPCODES_FORMAT` mappings are correct [tests/test_dex.py:174-228]().
- **testcode**: Compares raw method bytecode against a simplified reference parser [tests/test_dexcodeparsing.py:15-53]().

Sources: [tests/test_dex.py:21-228](), [tests/test_dexcodeparsing.py:13-53]()

### Analysis Tests
The `AnalysisTest` class in `test_analysis.py` validates the high-level `Analysis` engine [androguard/core/analysis/analysis.py:1-1]().
- **testAPK**: Validates counts of internal vs. external classes and methods [tests/test_analysis.py:20-120]().
- **testMultiDexExternal**: Specifically tests how the `Analysis` object handles class references across multiple DEX files when they are added sequentially [tests/test_analysis.py:167-207]().
- **testXrefs**: Verifies that `create_xref()` correctly populates `XREF_TO` and `XREF_FROM` relationships.

Sources: [tests/test_analysis.py:13-207]()

### AXML and ARSC Tests
- **test_axml.py**: Tests the `AXMLPrinter` and `AXMLParser`. It includes checks for attribute name sanitization and invalid XML character handling [tests/test_axml.py:92-230]().
- **test_arsc.py**: Validates the `ARSCParser`, testing resource ID resolution via `get_res_id_by_key` [tests/test_arsc.py:52-62](), locale-specific string retrieval [tests/test_arsc.py:121-149](), and configuration fallback logic [tests/test_arsc.py:177-223]().

Sources: [tests/test_axml.py:91-230](), [tests/test_arsc.py:32-223]()

### Decompiler Tests
Decompiler validation ensures the DAD (DAD is A Decompiler) engine produces valid Java source and AST structures.
- **testSimplification**: Verifies expression simplification logic [tests/test_decompiler.py:12-18]().
- **testArrays**: Checks for correct array initialization decompilation [tests/test_decompiler.py:19-34]().
- **test_all_decompiler**: Iterates through all methods in a sample APK to ensure the decompiler does not crash and produces expected output types [tests/test_decompiler.py:35-57]().

Sources: [tests/test_decompiler.py:1-80]()

### Miscellaneous and Specialized Tests
- **test_strings.py**: Validates MUTF-8 encoding/decoding via `androguard.core.mutf8` [tests/test_strings.py:33-100]() and ensures complex Unicode strings are correctly handled in DEX files [tests/test_strings.py:11-31]().
- **test_types.py**: Tests the conversion of Dalvik literals to Python types [tests/test_types.py:141-164]().
- **test_misc.py**: Tests utility functions like `clean_file_name` [tests/test_misc.py:10-43]() and `get_package_class_name` [tests/test_misc.py:44-96]().
- **test_rename.py**: Ensures that renaming methods, fields, and classes correctly updates the internal `DEX` and `Analysis` structures [tests/test_rename.py:10-41]().
- **test_annotations.py**: Validates the extraction of Android annotations from DEX files [tests/test_annotations.py:9-30]().

Sources: [tests/test_strings.py:10-103](), [tests/test_types.py:139-166](), [tests/test_misc.py:9-98](), [tests/test_rename.py:10-44](), [tests/test_annotations.py:9-30]()

## Test Data Directory Layout

The `tests/data` directory is the source of truth for all binary fixtures. For details, see [Test Infrastructure and Data](#8.1).

| Directory | Content Type | Example File |
|-----------|--------------|--------------|
| `tests/data/APK/` | Full APKs and raw DEX | `TestActivity.apk`, `classes.dex` |
| `tests/data/AXML/` | Binary XML files | `AndroidManifest.xml` |
| `tests/data/AndroguardTest/` | Android project source | Used to generate test fixtures |

Sources: [tests/test_dex.py:24-25](), [tests/test_analysis.py:15-16](), [tests/test_axml.py:10]()

---

# Page: Test Infrastructure and Data

# Test Infrastructure and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/APK/ExceptionHandling.dex](tests/data/APK/ExceptionHandling.dex)
- [tests/data/APK/FieldsTest.dex](tests/data/APK/FieldsTest.dex)
- [tests/data/APK/apksig/v31-ec-p256-2-tgt-33-1-tgt-28-targetSdk-30.apk](tests/data/APK/apksig/v31-ec-p256-2-tgt-33-1-tgt-28-targetSdk-30.apk)
- [tests/data/AXML/compact-entry.apk](tests/data/AXML/compact-entry.apk)
- [tests/data/AndroguardTest/app/build/outputs/apk/debug/app-debug.apk](tests/data/AndroguardTest/app/build/outputs/apk/debug/app-debug.apk)
- [tests/data/native-decl/NativeOnly.dex](tests/data/native-decl/NativeOnly.dex)
- [tests/data/native-decl/NativeOnly.java](tests/data/native-decl/NativeOnly.java)
- [tests/test_decompiler_native.py](tests/test_decompiler_native.py)

</details>



This page details the infrastructure used to validate Androguard's functionality. The project employs a comprehensive suite of test data, including raw DEX files, AXML binaries, and full Android applications (APKs) to ensure regression testing and feature validation across the static analysis engine.

## Test Data Directory Layout

The test data is organized within the `tests/data` directory, categorized by the specific Android format or feature being tested.

| Directory | Content Type | Purpose |
| :--- | :--- | :--- |
| `tests/data/APK/` | `.apk`, `.dex`, `.arsc` | General APK structure, multi-dex, and signature verification tests [tests/test_decompiler_native.py:17-18](). |
| `tests/data/AXML/` | `.apk`, `.xml` | Tests for Binary XML parsing, including obfuscated or compact entries [tests/data/AXML/compact-entry.apk:1-2](). |
| `tests/data/native-decl/` | `.dex`, `.java` | Specifically for testing methods without Dalvik code (native and abstract) [tests/test_decompiler_native.py:2-8](). |
| `tests/data/AndroguardTest/` | Android Project | Source code for a dedicated test application used to generate complex analysis scenarios [tests/data/AndroguardTest/app/build/outputs/apk/debug/app-debug.apk:1-2](). |

**Sources:** [tests/test_decompiler_native.py:17-18](), [tests/data/AXML/compact-entry.apk:1-2](), [tests/data/native-decl/NativeOnly.java:1-4]().

---

## The AndroguardTest Project

The `AndroguardTest` directory contains a full Android Studio project. This project is compiled into `app-debug.apk` and is used to verify:
* **XREFs:** Cross-references between classes and methods.
* **Complex Control Flow:** Try-catch blocks and exception handling logic [tests/data/APK/ExceptionHandling.dex:1-6]().
* **Resource Access:** Verification of `ARSC` parsing and `public.xml` resolution.
* **Field Analysis:** Static and instance field access patterns [tests/data/APK/FieldsTest.dex:1-4]().

### Data Flow: From Source to Test
The following diagram illustrates how source code in the test infrastructure is transformed into analysis targets for the `unittest` suite.

**Test Data Transformation Flow**
```mermaid
graph TD
    subgraph "Source Space (tests/data/)"
        A["NativeOnly.java"] -- "javac / d8" --> B["NativeOnly.dex"]
        C["AndroguardTest Project"] -- "gradlew assembleDebug" --> D["app-debug.apk"]
    end

    subgraph "Test Execution (tests/)"
        E["test_decompiler_native.py"] -- "AnalyzeDex()" --> F["DEX Object"]
        G["test_apk.py"] -- "AnalyzeAPK()" --> H["APK Object"]
        
        B --> E
        D --> G
    end

    subgraph "Code Entities"
        F --> I["DvMethod"]
        I --> J["Writer.write_method()"]
        H --> K["ARSCParser"]
    end
```
**Sources:** [tests/test_decompiler_native.py:32-39](), [tests/data/native-decl/NativeOnly.java:1-4](), [tests/data/APK/FieldsTest.dex:1-4]().

---

## Patterns for Writing New Tests

Tests typically follow a pattern of loading a fixture, performing analysis, and asserting specific properties of the resulting Androguard objects.

### 1. Analyzing DEX Fixtures
For testing bytecode-level features (like native method declarations), the `AnalyzeDex` utility is used to obtain the `DEX` and `Analysis` (`dx`) objects.

* **Example:** `NativeMethodPrototypeTest` verifies that methods without code items (native/abstract) still retain their argument lists in the decompiler output [tests/test_decompiler_native.py:20-32]().
* **Logic:** The test iterates through `dx.get_methods()`, identifies the target by name, and wraps it in a `DvMethod` for processing [tests/test_decompiler_native.py:35-39]().

### 2. Analyzing APK Fixtures
For signature or manifest testing, `AnalyzeAPK` is used. This is common for validating different signature versions (v1, v2, v3, v3.1) [tests/data/APK/apksig/v31-ec-p256-2-tgt-33-1-tgt-28-targetSdk-30.apk:1-2]().

### 3. Native and Abstract Method Validation
A specific edge case in Androguard's decompiler was the handling of methods without `Dalvik code items`. Since `DvMethod.lparams` is only populated when code exists, tests in `test_decompiler_native.py` ensure that `params_type` is used as a fallback [tests/test_decompiler_native.py:2-8]().

**Code Entity Association**
```mermaid
graph LR
    subgraph "Androguard API"
        M1["AnalyzeDex"] --> D1["DEX"]
        M1 --> A1["Analysis"]
        A1 -- "get_methods()" --> MA["MethodAnalysis"]
        MA -- "get_method()" --> EM["EncodedMethod"]
    end

    subgraph "Decompiler Components"
        DV["DvMethod(MA)"] --> PR["process()"]
        PR --> W["Writer"]
        W -- "write_method()" --> OUT["Java Source"]
    end

    subgraph "Test Assertions"
        T1["test_native_method_keeps_argument_list"] -- "assertIn" --> OUT
    end
```
**Sources:** [tests/test_decompiler_native.py:32-48](), [tests/test_decompiler_native.py:56-66]().

---

## Specialized Test Data

### AXML and Resources
The directory `tests/data/AXML` contains APKs with specific resource configurations, such as `compact-entry.apk`, which tests the `ARSCParser`'s ability to handle optimized resource tables [tests/data/AXML/compact-entry.apk:1-2]().

### Exception Handling
The `ExceptionHandling.dex` fixture contains methods with complex `try-catch` and `throw` logic. This is used to validate the `Analysis` class's ability to map exception handlers and the decompiler's ability to reconstruct `try` blocks [tests/data/APK/ExceptionHandling.dex:1-6]().

### Field Analysis
`FieldsTest.dex` contains various field types:
* Static fields (`i am static`)
* Instance fields
* System out references (`Ljava/io/PrintStream;`)
These are used to verify `FieldAnalysis` and XREF generation for field access [tests/data/APK/FieldsTest.dex:3-4]().

**Sources:** [tests/data/APK/ExceptionHandling.dex:1-6](), [tests/data/APK/FieldsTest.dex:1-4](), [tests/data/AXML/compact-entry.apk:1-2]().

---

# Page: Key Test Modules

# Key Test Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/cli/__init__.py](androguard/cli/__init__.py)
- [androguard/cli/cli.py](androguard/cli/cli.py)
- [androguard/cli/main.py](androguard/cli/main.py)
- [androguard/core/apk/__init__.py](androguard/core/apk/__init__.py)
- [requirements.txt](requirements.txt)
- [tests/parse_dex.py](tests/parse_dex.py)
- [tests/test_analysis.py](tests/test_analysis.py)
- [tests/test_apk.py](tests/test_apk.py)
- [tests/test_arsc.py](tests/test_arsc.py)
- [tests/test_axml.py](tests/test_axml.py)
- [tests/test_callgraph.py](tests/test_callgraph.py)
- [tests/test_decompiler.py](tests/test_decompiler.py)
- [tests/test_dex.py](tests/test_dex.py)
- [tests/test_dexcodeparsing.py](tests/test_dexcodeparsing.py)
- [tests/test_misc.py](tests/test_misc.py)
- [tests/test_rename.py](tests/test_rename.py)
- [tests/test_strings.py](tests/test_strings.py)
- [tests/test_types.py](tests/test_types.py)

</details>



This page provides a technical walkthrough of the primary test modules within Androguard. These tests serve as both validation for the engine and as a reference implementation for using the Androguard API. The test suite is built on the `unittest` framework and utilizes a variety of specialized APK and DEX files located in the `tests/data/` directory.

## APK Parsing and Signature Verification (`test_apk.py`)

The `test_apk.py` module focuses on the `APK` class, ensuring that Android application packages are correctly parsed and their security signatures (v1, v2, and v3) are verified.

### Implementation Details
*   **Ingestion**: Tests validate that `APK` objects can be initialized from file paths, raw bytes, or file-like objects [tests/test_apk.py:21-55]().
*   **Signature Analysis**: It verifies the presence of v1 (JAR signing) and v2/v3 (APK Signature Scheme) signatures [tests/test_apk.py:108-163]().
*   **Certificate Extraction**: The module checks if certificates are correctly unpacked into DER format and matches them against expected fingerprints (MD5, SHA1, SHA256) [tests/test_apk.py:71-144]().

### Code Mapping: APK Verification
| Code Entity | Role in Testing |
| :--- | :--- |
| `androguard.core.apk.APK` | The primary object under test for parsing and signature extraction [androguard/core/apk/__init__.py:408](). |
| `APK.is_signed()` | Validates if any signature exists [tests/test_apk.py:115](). |
| `APK.get_certificates_v2()` | Extracts `asn1crypto.x509.Certificate` objects from V2 blocks [tests/test_apk.py:166](). |
| `AnalyzeAPK` | Convenience wrapper tested for returning the (A, D, DX) triplet [tests/test_apk.py:28-35](). |

**Sources:** [tests/test_apk.py:1-189](), [androguard/core/apk/__init__.py:1-213]()

---

## DEX Analysis and Opcodes (`test_dex.py`)

The `test_dex.py` module validates the `DEX` class and the disassembly engine. It ensures that Dalvik bytecode is correctly interpreted and that the internal DEX structures (StringIds, TypeIds, ProtoIds, etc.) match the Android specification.

### Data Flow for DEX Validation
1.  **Header Parsing**: Validates the counts for ClassDefs, Strings, Fields, and Methods against the DEX header [tests/test_dex.py:27-60]().
2.  **Access Flags**: Confirms that visibility and modifier flags (e.g., `public`, `static`, `constructor`) are correctly parsed for classes, methods, and fields [tests/test_dex.py:61-172]().
3.  **Instruction Coverage**: Iterates through the `DALVIK_OPCODES_FORMAT` to ensure the disassembler can handle every valid opcode value (0-255) [tests/test_dex.py:175-182]().

### Natural Language to Code Entity Space: DEX Parsing
```mermaid
graph TD
    subgraph "DEX Structure Space"
        A["DEX Header"] --> B["String IDs"]
        A --> C["Type IDs"]
        A --> D["Method IDs"]
        A --> E["Class Definitions"]
    end

    subgraph "Code Entity Space"
        B -- "vm.get_len_strings()" --> B1["test_dex.py:51"]
        C -- "vm.get_len_types()" --> C1["test_dex.py:52"]
        D -- "vm.get_len_methods()" --> D1["test_dex.py:53"]
        E -- "vm.get_len_classes()" --> E1["test_dex.py:50"]
    end
```
**Sources:** [tests/test_dex.py:12-182](), [androguard/core/dex.py]()

---

## Static Analysis and XREFs (`test_analysis.py`)

This module tests the `Analysis` class, which is responsible for linking multiple DEX files and generating cross-references (XREFs).

### Key Functional Tests
*   **Multi-DEX Coordination**: Validates that classes spread across `classes.dex` and `classes2.dex` are correctly aggregated into a single `Analysis` session [tests/test_analysis.py:158-207]().
*   **External vs Internal**: Differentiates between classes defined within the APK and external API stubs (e.g., `Landroid/app/Activity;`) [tests/test_analysis.py:28-57]().
*   **Search Utilities**: Tests the regex-based search functions `find_classes`, `find_methods`, and `find_strings` [tests/test_analysis.py:63-120]().

**Sources:** [tests/test_analysis.py:13-207](), [androguard/core/analysis/analysis.py]()

---

## Resources and Binary XML (`test_axml.py` & `test_arsc.py`)

These modules verify the parsing of Android's binary XML (AXML) and the resource table (`resources.arsc`).

### AXML Parsing (`test_axml.py`)
*   **Namespace Handling**: Ensures that Android namespaces are correctly resolved and attribute names are fixed if they contain illegal characters [tests/test_axml.py:92-206]().
*   **XML Comparison**: Uses `xml_compare` to verify that Androguard's decompiled XML matches the expected structure of the original manifest [tests/test_axml.py:31-88]().

### Resource Resolution (`test_arsc.py`)
*   **Resource ID Mapping**: Validates `get_res_id_by_key` to ensure hex IDs (e.g., `0x7f...`) resolve to the correct string names [tests/test_arsc.py:52-62]().
*   **Configuration Fallback**: Tests how Androguard handles resource selection based on `ARSCResTableConfig` (e.g., density, locale, or SDK version) [tests/test_arsc.py:177-220]().

**Sources:** [tests/test_axml.py:91-206](), [tests/test_arsc.py:32-220]()

---

## Decompiler Validation (`test_decompiler.py`)

The `test_decompiler.py` module validates the DAD (DAD is A Decompiler) output.

### Decompilation Pipeline
The tests invoke `DvMethod` and `DvClass` to process DEX objects into Java source or Abstract Syntax Trees (AST).
*   **Simplification**: Checks if mathematical expressions are simplified during decompilation (e.g., bitwise OR/AND operations) [tests/test_decompiler.py:12-17]().
*   **Array Reconstruction**: Verifies that Dalvik `fill-array-data` payloads are correctly reconstructed into Java array initializers like `{20, 30, 40, 50};` [tests/test_decompiler.py:19-34]().
*   **AST Output**: Ensures that the `doAST=True` flag produces a valid Python dictionary containing the method body [tests/test_decompiler.py:59-70]().

### Code Mapping: Decompiler Entities
```mermaid
graph LR
    subgraph "Natural Language: Decompilation Steps"
        S1["Parse Bytecode"]
        S2["Build CFG"]
        S3["Simplify Expressions"]
        S4["Generate Java/AST"]
    end

    subgraph "Code Entity: DAD Components"
        S1 --> M1["DvMethod.process()"]
        S2 --> M2["androguard.decompiler.decompile"]
        S3 --> M3["test_decompiler.py:17"]
        S4 --> M4["ms.get_source() / ms.get_ast()"]
    end
    
    M1 -- "uses" --> M2
    M3 -- "validates" --> M4
```
**Sources:** [tests/test_decompiler.py:1-80](), [androguard/decompiler/decompile.py]()

---

## Call Graph and Type Logic (`test_callgraph.py` & `test_types.py`)

*   **Call Graph**: Validates the construction of the `networkx` graph representing method calls across the application.
*   **Literal Handling**: `test_types.py` ensures that literal values (doubles, floats, longs) are correctly sign-extended or padded when extracted from Dalvik instructions [tests/test_types.py:109-137](). It uses a `VALUES` map to compare Androguard's extracted literals against known constants [tests/test_types.py:12-106]().

**Sources:** [tests/test_types.py:1-163](), [tests/test_callgraph.py]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/core/apk/__init__.py](androguard/core/apk/__init__.py)
- [androguard/core/axml/__init__.py](androguard/core/axml/__init__.py)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [androguard/core/dex/__init__.py](androguard/core/dex/__init__.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [androguard/misc.py](androguard/misc.py)
- [androguard/pentest/__init__.py](androguard/pentest/__init__.py)
- [androguard/pentest/modules/code_loading/native.js](androguard/pentest/modules/code_loading/native.js)
- [androguard/pentest/modules/helpers/pinning/ssl.js](androguard/pentest/modules/helpers/pinning/ssl.js)
- [androguard/session.py](androguard/session.py)
- [androguard/util.py](androguard/util.py)
- [tests/test_apk.py](tests/test_apk.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used throughout the Androguard toolkit. It serves as a technical reference for onboarding engineers to map natural language concepts to their respective implementations in the code.

## Core Analysis Objects

### Analysis (VMX)
The central container for multi-DEX analysis. It orchestrates cross-references (XREFs) between different DEX files and provides a unified view of the application's logic.
*   **Implementation**: `Analysis` class in [androguard/core/analysis/analysis.py:465-470]().
*   **Key Function**: `create_xref()` triggers the resolution of all internal and external references by iterating through classes and methods to identify calls, field accesses, and string usages [androguard/core/analysis/analysis.py:1088-1110]().

### APK
Represents a complete Android Application Package. It handles the parsing of the ZIP structure, `AndroidManifest.xml`, and resource tables.
*   **Implementation**: `APK` class in [androguard/core/apk/__init__.py:456-460]().
*   **Resource Resolution**: Uses `ARSCParser` to resolve resource IDs (e.g., `@0x7f010001`) to their actual values or file paths [androguard/core/apk/__init__.py:42-52]().
*   **Signature Verification**: Supports V1 (JAR), V2, V3, and V3.1 signature schemes [androguard/core/apk/__init__.py:150-250]().

### DEX (VM)
Represents a single Dalvik Executable file. It parses the DEX header, string/type/method/field IDs, and class definitions.
*   **Implementation**: `DEX` class in [androguard/core/dex/__init__.py:2618-2622]().
*   **Data Structure**: Maps to standard DEX format sections like `StringIdItem`, `TypeIdItem`, `ProtoIdItem`, `FieldIdItem`, and `MethodIdItem` [androguard/core/dex/__init__.py:29-35]().

### Session
A persistence layer that allows saving and loading analysis states. It tracks analyzed APKs and DEX files to avoid redundant parsing in interactive environments or large-scale batch processing.
*   **Implementation**: `Session` class in [androguard/session.py:13-23]().
*   **Persistence**: Utilizes the `dataset` library to manage SQLite connections for storing session metadata and events [androguard/session.py:39-43]().

---

## Static Analysis Terminology

### Basic Block (DEXBasicBlock)
A sequence of instructions with exactly one entry point and one exit point. It contains no jump or branch instructions except at the very end.
*   **Implementation**: `DEXBasicBlock` in [androguard/core/analysis/analysis.py:179-185]().
*   **Container**: Managed by the `BasicBlocks` collection which represents all blocks within a specific method [androguard/core/analysis/analysis.py:113-118]().

### XREF (Cross-Reference)
A link between code entities (Methods, Classes, Strings, Fields) indicating usage.
*   **Types**: Defined in `REF_TYPE` (e.g., `INVOKE_VIRTUAL`, `REF_NEW_INSTANCE`, `REF_CLASS_USAGE`) [androguard/core/analysis/analysis.py:30-49]().
*   **Directions**: 
    *   `XREF_FROM`: The source of the reference (e.g., which method calls this one?).
    *   `XREF_TO`: The target of the reference (e.g., which methods does this one call?).

### DAD (DAD is A Decompiler)
The internal Androguard engine for converting Dalvik bytecode back into Java source code or an Abstract Syntax Tree (AST).
*   **Wrapper**: `DecompilerDAD` in [androguard/decompiler/decompiler.py:38-42]().
*   **Entities**: Operates on `DvClass` and `DvMethod` objects to perform control flow analysis and code generation [androguard/decompiler/decompiler.py:74-82]().

---

## Data Flow: File Ingestion to Analysis
The following diagram illustrates how raw files are transformed into high-level analysis objects.

### Object Mapping Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Android App File (.apk)"] --> [A_FILE]
        ["Dalvik Executable (.dex)"] --> [B_FILE]
        ["Cross-References"] --> [C_XREF]
        ["Java Source"] --> [D_JAVA]
    end

    subgraph "Code Entity Space"
        [A_FILE] -- "parsed by" --> APK_Class["APK (androguard/core/apk/__init__.py)"]
        [B_FILE] -- "parsed by" --> DEX_Class["DEX (androguard/core/dex/__init__.py)"]
        APK_Class -- "get_all_dex()" --> DEX_Class
        DEX_Class -- "dx.add()" --> Analysis_Class["Analysis (androguard/core/analysis/analysis.py)"]
        Analysis_Class -- "triggers" --> XREF["create_xref()"]
        Analysis_Class -- "decompiled by" --> DAD["DecompilerDAD (androguard/decompiler/decompiler.py)"]
    end

    XREF -.-> [C_XREF]
    DAD -.-> [D_JAVA]
```
**Sources**: [androguard/core/apk/__init__.py:456](), [androguard/core/dex/__init__.py:2618](), [androguard/core/analysis/analysis.py:465](), [androguard/decompiler/decompiler.py:38](), [androguard/misc.py:66-80]()

---

## Dynamic Instrumentation (Pentest)

### Pentest
The main controller for Frida-based dynamic analysis. It manages device connections, script injection, and message handling between Python and JavaScript.
*   **Implementation**: `Pentest` class in [androguard/pentest/__init__.py:24-37]().
*   **Spawn Gating**: A Frida technique used by Androguard to intercept process creation. This ensures instrumentation is active from the very first instruction of the app [androguard/pentest/__init__.py:112-115]().

### Androguard Message Handler
A callback function that processes JSON messages sent from Frida JavaScript hooks back to the Python environment.
*   **Implementation**: `androguard_message_handler` in [androguard/pentest/__init__.py:144-150]().
*   **Event Types**: 
    *   `AG-EVENT`: Represents intercepted method calls and their parameters [androguard/pentest/__init__.py:154-187]().
    *   `AG-SYSTEM`: Represents environmental changes or system-level notifications [androguard/pentest/__init__.py:190-218]().

---

## System Architecture Diagram
This diagram bridges the communication between the Python Analysis layer and the Dynamic Instrumentation layer.

### Analysis & Instrumentation Bridge
```mermaid
graph LR
    subgraph "Python Environment"
        S["Session (androguard/session.py)"]
        P["Pentest (androguard/pentest/__init__.py)"]
        M["MessageQueue (androguard/pentest/queue.Queue)"]
    end

    subgraph "Android Device (Frida)"
        JS["internal/utils.js"]
        Hook["Java.use().implementation"]
    end

    P -- "load_scripts()" --> JS
    JS -- "send({id: 'AG-EVENT'})" --> P
    P -- "androguard_message_handler()" --> M
    M -- "insert_event()" --> S
```
**Sources**: [androguard/session.py:105-115](), [androguard/pentest/__init__.py:129-144](), [androguard/pentest/__init__.py:172-186]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **AXML** | Android Binary XML | The compiled XML format used in APKs, parsed by `AXMLParser` [androguard/core/axml/__init__.py:49]() |
| **ARSC** | Android Resource Table | The `resources.arsc` file containing resource mappings, handled by `ARSCParser` [androguard/core/axml/__init__.py:47]() |
| **CFG** | Control Flow Graph | A graph representation of code execution paths generated via `BasicBlocks` [androguard/core/analysis/analysis.py:113]() |
| **LEB128** | Little-Endian Base 128 | A variable-length integer encoding used throughout the DEX format [androguard/core/dex/__init__.py:71-72]() |
| **MUTF-8** | Modified UTF-8 | A variation of UTF-8 used by the Dalvik Virtual Machine for string storage [androguard/core/mutf8.py]() |
| **XREF** | Cross-Reference | Static analysis logic for finding usage of code entities in `Analysis.create_xref` [androguard/core/analysis/analysis.py:1088]() |

**Sources**: [androguard/core/axml/__init__.py:47-49](), [androguard/core/analysis/analysis.py:113](), [androguard/core/dex/__init__.py:71]()