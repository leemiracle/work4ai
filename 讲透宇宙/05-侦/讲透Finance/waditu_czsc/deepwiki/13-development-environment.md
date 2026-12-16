<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 13 Development Environment · fetched 2026-11-12 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [czsc/utils/weights_convert.py](czsc/utils/weights_convert.py)
- [examples/use_backtest_report.py](examples/use_backtest_report.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the development environment configuration for the CZSC project, including IDE settings, code formatting standards, linting tools, testing setup, and dependency management. It provides guidance for contributors on setting up a consistent development environment and understanding the project's quality control mechanisms.

For information about package structure and deployment, see [Package Structure and Build System](#12.1). For CI/CD pipeline configuration, see [CI/CD Pipeline](#12.3).

---

## Development Tool Chain Overview

The CZSC project uses a standardized development toolchain to ensure code quality and consistency across contributors. The following diagram illustrates how the various tools integrate:

```mermaid
graph TB
    subgraph "IDE Layer"
        VSCode["VS Code<br/>.vscode/settings.json<br/>.vscode/extensions.json"]
    end
    
    subgraph "Code Quality Tools"
        Black["Black Formatter<br/>line-length: 120<br/>pyproject.toml[tool.black]"]
        Isort["isort<br/>Import Sorting"]
        Flake8["flake8<br/>Style Checking"]
        Ruff["ruff<br/>Fast Linting"]
        MyPy["Type Checking<br/>python.analysis.typeCheckingMode"]
    end
    
    subgraph "Testing Framework"
        Pytest["pytest<br/>pyproject.toml[tool.pytest.ini_options]<br/>testpaths=['test']"]
        Coverage["pytest-cov<br/>Coverage Analysis"]
    end
    
    subgraph "Dependency Management"
        UVLock["uv.lock<br/>Deterministic Builds"]
        PyProject["pyproject.toml<br/>dependencies + optional-dependencies"]
    end
    
    subgraph "Build System"
        Hatchling["hatchling<br/>Build Backend"]
        Build["build<br/>Package Builder"]
        Twine["twine<br/>PyPI Publisher"]
    end
    
    VSCode --> Black
    VSCode --> Isort
    VSCode --> Flake8
    VSCode --> Ruff
    VSCode --> MyPy
    VSCode --> Pytest
    
    Black --> PyProject
    Pytest --> PyProject
    
    PyProject --> UVLock
    PyProject --> Hatchling
    
    Hatchling --> Build
    Build --> Twine
    
    Pytest --> Coverage
    
    style Black fill:#f9f9f9
    style Pytest fill:#f9f9f9
    style UVLock fill:#f9f9f9
    style Hatchling fill:#f9f9f9
```

**Sources:** [pyproject.toml:1-166](), [.vscode/settings.json:1-25](), [.vscode/extensions.json:1-10]()

---

## VS Code Configuration

### Workspace Settings

The project includes pre-configured VS Code settings in [.vscode/settings.json:1-25]() to ensure consistent development experience:

| Setting | Value | Purpose |
|---------|-------|---------|
| `python.defaultInterpreterPath` | `.venv/Scripts/python.exe` | Use project virtual environment |
| `python.analysis.typeCheckingMode` | `basic` | Enable basic type checking via Pylance |
| `python.analysis.autoImportCompletions` | `true` | Auto-complete imports |
| `python.analysis.indexing` | `true` | Enable project-wide indexing |
| `python.testing.pytestEnabled` | `true` | Use pytest as test framework |
| `python.testing.pytestArgs` | `["test", "-s", "--log-cli-level=INFO"]` | Pytest execution arguments |

#### File Exclusions

The workspace automatically hides build artifacts and cache directories from the file explorer:

```json
"files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true,
    ".pytest_cache": true,
    ".mypy_cache": true,
    "**/node_modules": true
}
```

**Sources:** [.vscode/settings.json:1-25]()

### Recommended Extensions

The project specifies essential VS Code extensions in [.vscode/extensions.json:1-10]():

```mermaid
graph LR
    subgraph "Core Extensions"
        Python["ms-python.python<br/>Python Language Support"]
    end
    
    subgraph "Formatting Extensions"
        BlackExt["ms-python.black-formatter<br/>Black Integration"]
        IsortExt["ms-python.isort<br/>Import Sorting"]
    end
    
    subgraph "Linting Extensions"
        Flake8Ext["ms-python.flake8<br/>Style Checker"]
        RuffExt["charliermarsh.ruff<br/>Fast Linter"]
    end
    
    subgraph "Testing Extensions"
        TestAdapter["ms-vscode.test-adapter-converter<br/>Test UI Integration"]
    end
    
    Python --> BlackExt
    Python --> IsortExt
    Python --> Flake8Ext
    Python --> RuffExt
    Python --> TestAdapter
```

**Sources:** [.vscode/extensions.json:1-10]()

---

## Code Formatting Standards

### Black Configuration

The project uses **Black** as the primary code formatter with custom configuration defined in [pyproject.toml:149-166]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `line-length` | `120` | Maximum line length (default is 88) |
| `exclude` | Various paths | Directories to skip during formatting |

#### Excluded Patterns

Black skips the following directories during formatting:
- `.eggs`, `.git`, `.hg` - Version control and build artifacts
- `.mypy_cache`, `.tox`, `.venv` - Tool caches and virtual environments
- `_build`, `buck-out`, `build`, `dist` - Build output directories
- `setup.py` - Legacy setup file

**Example formatting command:**
```bash
black czsc/ --line-length 120
```

**Sources:** [pyproject.toml:149-166]()

---

## Linting and Quality Checks

### Linting Tool Stack

The project employs multiple linting tools for comprehensive code quality checks:

```mermaid
graph TB
    SourceCode["Source Code<br/>czsc/**/*.py"]
    
    subgraph "Static Analysis"
        Flake8["flake8<br/>PEP 8 Style Guide<br/>Code Smells"]
        Ruff["ruff<br/>Fast Rust-based Linter<br/>Replaces multiple tools"]
    end
    
    subgraph "Type Analysis"
        Pylance["Pylance<br/>python.analysis.typeCheckingMode: basic<br/>Static Type Inference"]
    end
    
    subgraph "Import Organization"
        Isort["isort<br/>Import Statement Sorting<br/>PEP 8 Compliance"]
    end
    
    SourceCode --> Flake8
    SourceCode --> Ruff
    SourceCode --> Pylance
    SourceCode --> Isort
    
    Flake8 --> QualityGate["Quality Gate"]
    Ruff --> QualityGate
    Pylance --> QualityGate
    Isort --> QualityGate
```

### Ruff Configuration

**Ruff** is a fast, Rust-based linter that replaces multiple Python tools (Flake8, isort, pyupgrade, etc.). It's recommended in [.vscode/extensions.json:7]() via the `charliermarsh.ruff` extension.

### Type Checking

Type checking is configured in [.vscode/settings.json:5]() with:
- `python.analysis.typeCheckingMode: "basic"` - Enables basic static type analysis
- The project includes stub files ([pyproject.toml:131]()) for type information:
  - `czsc/__init__.pyi` - Type stubs for main module
  - `czsc/py.typed` - PEP 561 marker for type information

**Sources:** [.vscode/settings.json:1-25](), [.vscode/extensions.json:1-10](), [pyproject.toml:131-132]()

---

## Testing Environment

### Pytest Configuration

The testing framework is configured in [pyproject.toml:137-148]() under `[tool.pytest.ini_options]`:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `testpaths` | `["test"]` | Directory containing test files |
| `python_files` | `["test_*.py"]` | Test file naming pattern |
| `python_functions` | `["test_*"]` | Test function naming pattern |
| `addopts` | `"--tb=short -v -s --log-cli-level=INFO"` | Default pytest arguments |

#### Pytest Arguments Explained

- `--tb=short` - Use short traceback format for failures
- `-v` - Verbose output showing individual test names
- `-s` - Disable output capture (show print statements)
- `--log-cli-level=INFO` - Display INFO-level logs during test execution

#### Warning Filters

The configuration suppresses common warnings that don't indicate real issues:

```python
filterwarnings = [
    "ignore::DeprecationWarning",
    "ignore::PendingDeprecationWarning",
    "ignore::FutureWarning:.*'T' is deprecated.*",  # Pandas datetime deprecation
    "ignore::RuntimeWarning:.*invalid value encountered in divide.*",  # Numerical edge cases
]
```

### Running Tests in VS Code

Tests can be executed via VS Code's Test Explorer using the configuration in [.vscode/settings.json:17-22]():

```json
"python.testing.pytestArgs": [
    "test",
    "-s",
    "--log-cli-level=INFO"
]
```

**Sources:** [pyproject.toml:137-148](), [.vscode/settings.json:17-22]()

---

## Development Dependencies

### Dependency Groups

The project organizes dependencies into several groups defined in [pyproject.toml:85-110]():

```mermaid
graph TB
    Core["Core Dependencies<br/>pandas, numpy, plotly, etc.<br/>pyproject.toml[project.dependencies]"]
    
    subgraph "Optional Groups"
        Test["test Group<br/>pytest>=7.0.0<br/>pytest-cov>=4.0.0"]
        Dev["dev Group<br/>ipython, jupyter<br/>black, isort, flake8"]
        Release["release Group<br/>twine<br/>build"]
        All["all Group<br/>Includes: test + dev + release"]
    end
    
    subgraph "Development Groups"
        DevGroup["dependency-groups.dev<br/>ipython>=8.37.0<br/>jupyter>=1.1.1<br/>pytest>=8.4.1<br/>pyyaml>=6.0.2<br/>tushare>=1.4.24"]
    end
    
    Core --> Test
    Core --> Dev
    Core --> Release
    
    Test --> All
    Dev --> All
    Release --> All
    
    Core --> DevGroup
```

#### Installation Commands

| Group | Command | Use Case |
|-------|---------|----------|
| Core only | `pip install czsc` | Production deployment |
| With testing | `pip install czsc[test]` | Running test suite |
| Development | `pip install czsc[dev]` | Code editing and analysis |
| Release | `pip install czsc[release]` | Package publishing |
| Full environment | `pip install czsc[all]` | Complete development setup |

#### Key Development Dependencies

**Testing (`test` group):**
- `pytest>=7.0.0` - Test framework
- `pytest-cov>=4.0.0` - Coverage reporting

**Development (`dev` group):**
- `ipython` - Interactive Python shell
- `jupyter` - Notebook environment
- `black` - Code formatter (120 char line length)
- `isort` - Import sorter
- `flake8` - Style checker

**Release (`release` group):**
- `twine` - PyPI package uploader
- `build` - PEP 517 build frontend

**Development Groups (`dependency-groups.dev`):**
- `ipython>=8.37.0` - Enhanced REPL
- `jupyter>=1.1.1` - Notebook server
- `pytest>=8.4.1` - Testing (specific version)
- `pyyaml>=6.0.2` - YAML parsing
- `tushare>=1.4.24` - Chinese market data (for examples)

**Sources:** [pyproject.toml:85-124]()

---

## Dependency Management with uv

### Deterministic Builds

The project uses `uv` for deterministic dependency resolution, with a lock file at [uv.lock:1-12](). This lock file:

1. Pins exact versions of all transitive dependencies
2. Includes multiple resolution markers for Python versions:
   - `python_full_version >= '3.14'`
   - `python_full_version >= '3.12' and python_full_version < '3.14'`
   - `python_full_version == '3.11.*'`
   - `python_full_version < '3.11'`

3. Supports platform-specific wheels for faster installation

### PyPI Index Configuration

The project is configured to use PyPI as the default package index in [pyproject.toml:81-83]():

```toml
[[tool.uv.index]]
url = "https://pypi.python.org/simple"
default = true
```

**Sources:** [uv.lock:1-12](), [pyproject.toml:81-83]()

---

## Build System Configuration

### Hatchling Backend

The project uses **hatchling** as its build backend, specified in [pyproject.toml:1-3]():

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### Package Data Inclusion

The build configuration ensures critical data files are included in distributions via [pyproject.toml:125-133]():

```mermaid
graph LR
    subgraph "Source Distribution (sdist)"
        SdistInclude["/czsc<br/>/tests<br/>/docs<br/>/README.md"]
        SdistExclude["Exclude:<br/>/.git<br/>/.github<br/>/docs/_build"]
    end
    
    subgraph "Wheel Distribution"
        WheelPackages["packages = ['czsc']"]
        WheelForceInclude["Force Include:<br/>china_calendar.feather<br/>minutes_split.feather<br/>__init__.pyi<br/>py.typed"]
    end
    
    SdistInclude --> Package["czsc-x.y.z.tar.gz"]
    SdistExclude -.->|"not included"| Package
    
    WheelPackages --> Wheel["czsc-x.y.z-py3-none-any.whl"]
    WheelForceInclude --> Wheel
```

#### Force-Included Files

These files are explicitly included in wheel distributions:
- `czsc/py/china_calendar.feather` - Chinese trading calendar data
- `czsc/py/minutes_split.feather` - Market timing data
- `czsc/__init__.pyi` - Type stub file
- `czsc/py.typed` - PEP 561 type information marker

**Sources:** [pyproject.toml:1-16](), [pyproject.toml:125-133]()

---

## Version Control Exclusions

The [.gitignore:1-120]() file ensures build artifacts and temporary files don't pollute the repository:

### Key Exclusion Categories

| Category | Patterns | Rationale |
|----------|----------|-----------|
| Python Bytecode | `__pycache__/`, `*.pyc`, `*.pyo` | Generated at runtime |
| Build Outputs | `build/`, `dist/`, `*.egg-info/` | Packaging artifacts |
| Test Artifacts | `.pytest_cache/`, `.coverage`, `htmlcov/` | Test run results |
| IDE Files | `.idea/`, `.vscode/` (not committed in this project) | Editor-specific |
| Virtual Environments | `.venv/`, `venv/`, `ENV/` | Local Python environments |
| Documentation Builds | `docs/_build/` | Sphinx output |
| Report Files | `*.html`, `*.pdf` (from backtests) | Generated reports |
| Data Files | `*.xlsx` | Example/test data |

### Special Exclusions

The project specifically excludes backtest report artifacts:
```
*backtest_report*.html
*backtest_report*.pdf
test_auto_report.html
```

These are generated by the reporting system (see [examples/use_backtest_report.py:1-81]()) and should not be version controlled.

**Sources:** [.gitignore:1-120](), [examples/use_backtest_report.py:1-81]()

---

## Development Workflow Summary

### Setting Up a Development Environment

```bash
# 1. Clone repository
git clone https://github.com/waditu/czsc.git
cd czsc

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install with development dependencies
pip install -e ".[all]"

# 4. Install recommended VS Code extensions
# Open VS Code, it will prompt to install recommended extensions

# 5. Verify setup
black --version
pytest --version
python -c "import czsc; print(czsc.__version__)"
```

### Daily Development Commands

| Task | Command |
|------|---------|
| Format code | `black czsc/ --line-length 120` |
| Sort imports | `isort czsc/` |
| Run linter | `flake8 czsc/` or `ruff check czsc/` |
| Run tests | `pytest` or use VS Code Test Explorer |
| Run specific test | `pytest test/test_specific.py -v` |
| Check coverage | `pytest --cov=czsc --cov-report=html` |
| Build package | `python -m build` |
| Install local build | `pip install -e .` |

**Sources:** [pyproject.toml:1-166](), [.vscode/settings.json:1-25]()

---

