<!-- source: DeepWiki mcp.deepwiki.com · repo cs01/gdbgui · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/installation.md](docs/installation.md)
- [noxfile.py](noxfile.py)

</details>



This document provides comprehensive instructions for developers who want to contribute to or modify the gdbgui project. It covers setting up a development environment, working with the codebase, testing, building, and publishing changes.

For information about installing and using gdbgui as an end user, see [Installation and Setup](#2).

## 1. Setting Up Development Environment

To develop gdbgui, you'll need to install several dependencies and set up your local environment.

### 1.1 Prerequisites

Before starting, ensure you have the following installed:

- **Python 3.13+**: The core backend language. [noxfile.py:11]()
- **nox**: Task automation tool used for all development workflows. [CONTRIBUTING.md:7-16]()
- **yarn**: JavaScript package manager for frontend dependencies. [CONTRIBUTING.md:18]()
- **GDB**: The GNU Debugger must be present on your system path. [docs/installation.md:78]()

You can install nox using `pipx` (recommended) or `pip`:

```bash
# Using pipx (recommended)
pipx install nox

# Using pip
pip install --user nox
```

### 1.2 Development Setup

The primary entry point for development is the `develop` nox session:

```bash
nox -s develop
```

This command performs the following actions:
1. Installs gdbgui in editable mode (`pip install -e .`). [noxfile.py:117]()
2. Runs `yarn install` to fetch frontend dependencies. [noxfile.py:118]()
3. Starts a concurrent process: `yarn start` to watch/rebuild JS files and `python -m gdbgui` to run the backend. [noxfile.py:120-121]()

**Note:** For browser testing, [disable browser caching](https://www.technipages.com/google-chrome-how-to-completely-disable-cache) to ensure changes are reflected immediately. [CONTRIBUTING.md:27]()

For details, see [Setting Up Development Environment](#5.1).

Sources: [noxfile.py:115-122](), [CONTRIBUTING.md:5-28](), [docs/installation.md:74-80]()

## 2. Development Workflow

The following diagram maps the high-level workflow to specific `nox` commands and code entities.

### Development Lifecycle Map
```mermaid
flowchart TD
    subgraph "Local Development"
        Start["nox -s develop"] -- "Spawns" --> YS["yarn start (Webpack Watch)"]
        Start -- "Spawns" --> PYM["python -m gdbgui"]
        YS -- "Updates" --> JS_DIR["gdbgui/static/js/"]
    end

    subgraph "Verification"
        Lint["nox -s lint"] -- "Runs" --> Black["black"]
        Lint -- "Runs" --> MyPy["mypy"]
        Lint -- "Runs" --> Prettier["prettier"]
        
        Test["nox -s tests"] -- "Calls" --> PT["python_tests (pytest)"]
        Test -- "Calls" --> JT["js_tests (yarn test)"]
    end

    subgraph "Distribution"
        Build["nox -s build"] -- "Creates" --> Dist["dist/ (sdist/wheel)"]
        Exe["nox -s build_executables_current_platform"] -- "Runs" --> ME["make_executable.py"]
        ME -- "Output" --> Bin["build/executable/gdbgui"]
    end

    PYM -.-> Lint
    Lint --> Test
    Test --> Build
```

Sources: [noxfile.py:37-58](), [noxfile.py:89-99](), [noxfile.py:115-122](), [noxfile.py:131-142](), [noxfile.py:165-171]()

## 3. Testing Framework

gdbgui utilizes separate testing stacks for the backend and frontend, unified under `nox`.

### 3.1 Python Tests
Backend tests are powered by `pytest` and `pytest-cov`. They reside in the `tests/` directory.
- **Command**: `nox -s python_tests` [noxfile.py:38]()
- **Coverage**: Configured via `.coveragerc`, targeting the `gdbgui` package. [noxfile.py:42]()

### 3.2 JavaScript Tests
Frontend tests use `Jest` and `ts-jest`.
- **Command**: `nox -s js_tests` [noxfile.py:48]()
- **Location**: Files are typically located in `gdbgui/src/js/tests`. [CONTRIBUTING.md:41]()

For details, see [Testing Framework](#5.2).

Sources: [noxfile.py:37-58](), [CONTRIBUTING.md:29-44]()

## 4. Code Quality and Linting

gdbgui enforces strict code quality through several tools:

| Tool | Purpose | Code Entity / Config |
| :--- | :--- | :--- |
| **Black** | Python Formatting | `black==22.10.0` [noxfile.py:25]() |
| **Mypy** | Static Type Checking | `mypy==1.6.1` [noxfile.py:28]() |
| **Flake8** | Python Linting | `flake8` [noxfile.py:27]() |
| **Vulture** | Dead Code Detection | `.vulture_whitelist.py` [noxfile.py:31]() |
| **Prettier** | JS/TS Formatting | `.prettierrc.js` [noxfile.py:19]() |

To run all checks: `nox -s lint`. [noxfile.py:89]()
To fix formatting: `nox -s autoformat`. [noxfile.py:102]()

Sources: [noxfile.py:13-33](), [noxfile.py:89-107]()

## 5. Build Process

The build system handles Python packaging, standalone binaries, and documentation.

### 5.1 Distribution Formats
- **Python Wheels**: Generated via `nox -s build`. This also triggers a frontend `yarn build` to ensure static assets are bundled. [noxfile.py:131-137]()
- **Standalone Binaries**: `PyInstaller` is used to create single-file executables for Linux, macOS, and Windows. [noxfile.py:165-171]()
- **PEX**: A Python Executable (PEX) file is generated in `build/executable/gdbgui.pex`. [noxfile.py:196-201]()

### 5.2 Internal Build Logic
The file `make_executable.py` contains the logic for configuring PyInstaller, including handling hidden imports and bundling the `gdbgui/static` directory. [noxfile.py:170]()

For details, see [Build Process](#5.3).

Sources: [noxfile.py:131-215](), [CONTRIBUTING.md:67-74]()

## 6. Documentation

Documentation is built using `mkdocs` with the `mkdocs-material` theme. [noxfile.py:23]()

- **Build**: `nox -s docs` creates the `site/` directory. [noxfile.py:110-112]()
- **Live Preview**: `nox -s watch_docs` starts a local server at `localhost:8000`. [noxfile.py:154-156]()
- **Deployment**: `nox -s publish_docs` deploys to the `gh-pages` branch. [noxfile.py:160-162]()

Sources: [noxfile.py:109-113](), [noxfile.py:153-163](), [CONTRIBUTING.md:46-65]()

## 7. Release Workflow

Publishing a new version follows a specific sequence:
1. Update `VERSION.txt`. [CONTRIBUTING.md:76]()
2. Ensure all CI tests pass on the `master` branch. [CONTRIBUTING.md:77]()
3. Run `nox -s publish`. This builds the package, uploads to PyPI via `twine`, and deploys documentation. [noxfile.py:145-151]()
4. Create a GitHub Release and attach the binary artifacts produced by CI. [CONTRIBUTING.md:79]()

Sources: [noxfile.py:144-151](), [CONTRIBUTING.md:75-80]()

---

