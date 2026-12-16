<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 12 Development and Deployment · fetched 2026-11-12 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [czsc/utils/ta.py](czsc/utils/ta.py)
- [czsc/utils/weights_convert.py](czsc/utils/weights_convert.py)
- [examples/use_backtest_report.py](examples/use_backtest_report.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of the CZSC library's development environment, build system, package structure, and deployment processes. It covers the tooling and configuration that supports development workflows, testing, continuous integration, and package distribution.

For detailed information about specific aspects:
- Package structure and build configuration: see [Package Structure and Build System](#12.1)
- Dependency specifications and management: see [Dependency Management](#12.2)
- Automated testing and CI/CD workflows: see [CI/CD Pipeline](#12.3)
- Testing framework and strategies: see [Testing Strategy](#12.4)
- API documentation generation: see [Documentation Generation](#12.5)

**Scope**: This page focuses on the infrastructure and tooling for building, testing, and distributing CZSC. It does not cover the core analysis algorithms (see [Core Analysis Engine](#2)) or strategy development workflows (see [Trading Strategy Orchestration](#5)).

## Build System Architecture

CZSC uses a modern Python packaging approach based on `pyproject.toml` with the **hatchling** build backend, replacing the legacy `setup.py` approach. The system supports both pure Python and Rust-accelerated components through the `rs-czsc` dependency.

```mermaid
graph TB
    subgraph "Source Code"
        PyCode["Python Source<br/>czsc/*.py"]
        RustDep["Rust Dependency<br/>rs-czsc>=0.1.17"]
        DataFiles["Package Data<br/>*.feather, *.pyi"]
    end
    
    subgraph "Build Configuration"
        PyProject["pyproject.toml<br/>hatchling build-backend"]
        SetupPy["setup.py<br/>(legacy support)"]
        UVLock["uv.lock<br/>Deterministic builds"]
    end
    
    subgraph "Build Process"
        Hatchling["hatchling.build<br/>PEP 517 builder"]
        SDist["Source Distribution<br/>czsc-x.y.z.tar.gz"]
        Wheel["Wheel Package<br/>czsc-x.y.z-py3-none-any.whl"]
    end
    
    subgraph "Distribution Targets"
        PyPI["PyPI<br/>pip install czsc"]
        LocalDev["Local Development<br/>pip install -e ."]
        UV["UV Package Manager<br/>uv pip install czsc"]
    end
    
    PyCode --> Hatchling
    RustDep --> Hatchling
    DataFiles --> Hatchling
    PyProject --> Hatchling
    SetupPy -.->|fallback| Hatchling
    UVLock --> UV
    
    Hatchling --> SDist
    Hatchling --> Wheel
    
    SDist --> PyPI
    Wheel --> PyPI
    PyPI --> LocalDev
    PyProject --> UV
    
    style PyProject fill:#f9f9f9
    style Hatchling fill:#f9f9f9
    style PyPI fill:#f9f9f9
```

**Sources**: [pyproject.toml:1-166](), [setup.py:1-37](), [uv.lock:1-10]()

### Dual Build System Configuration

CZSC maintains both modern (`pyproject.toml`) and legacy (`setup.py`) build configurations for compatibility. The primary build system uses **PEP 517** standards with hatchling as the build backend:

```mermaid
graph LR
    subgraph "Modern Build (Primary)"
        PT[pyproject.toml]
        Hatch[hatchling]
        PT --> Hatch
    end
    
    subgraph "Legacy Build (Fallback)"
        Setup[setup.py]
        STools[setuptools]
        Setup --> STools
    end
    
    subgraph "Build Outputs"
        Hatch --> Wheel1[Wheel]
        Hatch --> SDist1[SDist]
        STools --> Wheel2[Wheel]
        STools --> SDist2[SDist]
    end
    
    PT -.->|reads version from| VerFile["czsc/__init__.py"]
    Setup -.->|reads version from| VerFile
    
    style PT fill:#f9f9f9
    style Hatch fill:#f9f9f9
```

Key build system features defined in [pyproject.toml:1-16]():

| Feature | Configuration | Purpose |
|---------|--------------|---------|
| **Build Backend** | `hatchling.build` | Modern PEP 517-compliant builder |
| **SDist Includes** | `/czsc`, `/tests`, `/docs`, `/README.md` | Source distribution contents |
| **SDist Excludes** | `/.git`, `/.github`, `/docs/_build` | Artifacts excluded from distribution |
| **Wheel Packages** | `["czsc"]` | Only the czsc package is included |
| **Version Source** | `czsc/__init__.py` | Dynamic version reading |

**Sources**: [pyproject.toml:1-16](), [pyproject.toml:125-135](), [setup.py:1-37]()

## Package Structure and Data Files

The CZSC package includes both Python code and essential data files. The build system handles special file inclusions through force-include directives:

```mermaid
graph TB
    subgraph "Package Root: czsc/"
        Core["Core Modules<br/>__init__.py"]
        Analyze["analyze/"]
        Objects["objects/"]
        Traders["traders/"]
        Utils["utils/"]
        
        subgraph "Special Files (force-include)"
            Calendar["py/china_calendar.feather<br/>Trading calendar data"]
            Minutes["py/minutes_split.feather<br/>Market timing data"]
            TypeStub["__init__.pyi<br/>Type hints"]
            PyTyped["py.typed<br/>PEP 561 marker"]
        end
    end
    
    subgraph "Build Configuration"
        ForceInclude["[tool.hatch.build.targets.wheel.force-include]"]
    end
    
    ForceInclude --> Calendar
    ForceInclude --> Minutes
    ForceInclude --> TypeStub
    ForceInclude --> PyTyped
    
    Core -.-> Analyze
    Core -.-> Objects
    Core -.-> Traders
    Core -.-> Utils
    
    style ForceInclude fill:#f9f9f9
    style Calendar fill:#f9f9f9
    style Minutes fill:#f9f9f9
```

The force-include mechanism in [pyproject.toml:128-132]() ensures critical data files are packaged correctly:

```toml
[tool.hatch.build.targets.wheel.force-include]
"czsc/py/china_calendar.feather" = "czsc/py/china_calendar.feather"
"czsc/py/minutes_split.feather" = "czsc/py/minutes_split.feather"
"czsc/__init__.pyi" = "czsc/__init__.pyi"
"czsc/py.typed" = "czsc/py.typed"
```

**Sources**: [pyproject.toml:125-132](), [setup.py:26-28]()

## Dependency Management Strategy

CZSC employs a multi-layered dependency management approach combining core dependencies, optional groups, and lockfile-based deterministic builds:

```mermaid
graph TB
    subgraph "Dependency Specification"
        Core["Core Dependencies<br/>[project.dependencies]<br/>37 packages"]
        Optional["Optional Dependencies<br/>[project.optional-dependencies]"]
        DevGroups["Development Groups<br/>[dependency-groups]"]
    end
    
    subgraph "Optional Groups"
        Test["test<br/>pytest, pytest-cov"]
        Dev["dev<br/>ipython, jupyter, black, isort, flake8"]
        Release["release<br/>twine, build"]
        All["all<br/>Combines test+dev+release"]
    end
    
    subgraph "Lock Files"
        UVLock["uv.lock<br/>Deterministic resolution<br/>Platform-specific hashes"]
        ReqTxt["requirements.txt<br/>(legacy)"]
    end
    
    subgraph "Core Categories"
        DataProc["Data Processing<br/>pandas, numpy, pyarrow"]
        Network["Network<br/>requests, requests_toolbelt"]
        Database["Databases<br/>redis, clickhouse_connect"]
        Cloud["Cloud Storage<br/>oss2"]
        Math["Math & Stats<br/>scipy, statsmodels, scikit-learn"]
        TechAnal["Technical Analysis<br/>TA-Lib>=0.6, rs-czsc>=0.1.17"]
        Viz["Visualization<br/>matplotlib, seaborn, plotly,<br/>pyecharts, lightweight-charts,<br/>streamlit"]
        PDF["PDF Generation<br/>reportlab>=4.0, kaleido"]
        Utils["Utilities<br/>tqdm, loguru, dill, tenacity,<br/>parse, Deprecated, cryptography,<br/>pytz, fonttools, polars"]
    end
    
    Core --> DataProc
    Core --> Network
    Core --> Database
    Core --> Cloud
    Core --> Math
    Core --> TechAnal
    Core --> Viz
    Core --> PDF
    Core --> Utils
    
    Optional --> Test
    Optional --> Dev
    Optional --> Release
    Optional --> All
    
    Core --> UVLock
    Optional --> UVLock
    DevGroups --> UVLock
    
    Core --> ReqTxt
    
    style Core fill:#f9f9f9
    style UVLock fill:#f9f9f9
    style TechAnal fill:#f9f9f9
```

### Dependency Categories

The [pyproject.toml:37-79]() defines 37 core dependencies organized by functionality:

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| **Data Processing** | pandas>=1.0.0, numpy, pyarrow, openpyxl, polars>=0.20.0 | Core data structures and I/O |
| **Network** | requests>=2.24.0, requests_toolbelt | HTTP communication |
| **Databases** | redis, clickhouse_connect | Weight persistence (see [Production Weight Management](#7)) |
| **Cloud Storage** | oss2 | Alibaba Cloud OSS integration |
| **Math/Stats** | scipy, statsmodels, scikit-learn | Statistical analysis |
| **Technical Analysis** | TA-Lib>=0.6, rs-czsc>=0.1.17.post251110 | Indicators and Rust acceleration |
| **Visualization** | matplotlib, seaborn, plotly, pyecharts>=1.9.1, lightweight-charts, streamlit | Charting and reporting |
| **PDF Generation** | reportlab>=4.0, kaleido | Report output |
| **Utilities** | tqdm>=4.66.4, loguru, dill, tenacity, parse, Deprecated, cryptography, pytz, fonttools | Cross-cutting concerns |

**Sources**: [pyproject.toml:37-79](), [requirements.txt:1-31]()

### Rust Acceleration Dependency

The `rs-czsc>=0.1.17.post251110` dependency provides Rust-optimized implementations of performance-critical operations. The version specification uses a **post-release tag** to ensure compatibility:

```python
# Safe import pattern used throughout codebase
try:
    import rs_czsc
    USE_RS = True
except ImportError:
    USE_RS = False
    print("rs_czsc not available, using pure Python implementation")
```

This dual-implementation strategy (see [Rust Acceleration with rs-czsc](#2.4)) allows graceful degradation when the Rust package is unavailable.

**Sources**: [pyproject.toml:57](), [czsc/utils/ta.py:442-492]()

## Development Environment Configuration

CZSC provides standardized development environment configurations for VS Code and includes recommendations for essential extensions:

```mermaid
graph TB
    subgraph "VS Code Configuration"
        Settings[".vscode/settings.json"]
        Extensions[".vscode/extensions.json"]
    end
    
    subgraph "Python Environment"
        Interpreter["Python Interpreter<br/>.venv/Scripts/python.exe"]
        Analysis["Type Checking<br/>mode: basic"]
        Testing["pytest Configuration<br/>testpaths: test/"]
    end
    
    subgraph "Code Quality Tools"
        Black["black<br/>Line length: 120"]
        Isort["isort<br/>Import sorting"]
        Flake8["flake8<br/>Linting"]
        Ruff["ruff<br/>Fast linter"]
    end
    
    subgraph "Recommended Extensions"
        PyExt["ms-python.python"]
        BlackExt["ms-python.black-formatter"]
        IsortExt["ms-python.isort"]
        Flake8Ext["ms-python.flake8"]
        RuffExt["charliermarsh.ruff"]
        TestExt["ms-vscode.test-adapter-converter"]
    end
    
    Settings --> Interpreter
    Settings --> Analysis
    Settings --> Testing
    
    Extensions --> PyExt
    Extensions --> BlackExt
    Extensions --> IsortExt
    Extensions --> Flake8Ext
    Extensions --> RuffExt
    Extensions --> TestExt
    
    Black -.->|configured in| Settings
    Testing -.->|configured in| Settings
    
    style Settings fill:#f9f9f9
    style Black fill:#f9f9f9
```

### Code Formatting Standards

The [pyproject.toml:149-165]() defines Black formatting standards:

```toml
[tool.black]
line-length = 120
exclude = '''
/(
    \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | _build
  | buck-out
  | build
  | dist
  | setup.py
)/
'''
```

Key formatting rules:
- **Line Length**: 120 characters (more permissive than PEP 8's 79)
- **Excluded Paths**: Build artifacts, virtual environments, version control
- **Build Files**: `setup.py` is excluded from formatting to maintain compatibility

**Sources**: [.vscode/settings.json:1-25](), [.vscode/extensions.json:1-10](), [pyproject.toml:149-165]()

### Test Configuration

The pytest configuration in [pyproject.toml:137-148]() establishes testing standards:

```toml
[tool.pytest.ini_options]
testpaths = ["test"]
python_files = ["test_*.py"]
python_functions = ["test_*"]
addopts = "--tb=short -v -s --log-cli-level=INFO"
filterwarnings = [
    "ignore::DeprecationWarning",
    "ignore::PendingDeprecationWarning",
    "ignore::FutureWarning:.*'T' is deprecated.*",
    "ignore::RuntimeWarning:.*invalid value encountered in divide.*",
]
```

Configuration details:
- **Test Discovery**: Files matching `test_*.py` in `test/` directory
- **Function Pattern**: Functions starting with `test_`
- **Output Options**: Short tracebacks (`--tb=short`), verbose mode (`-v`), no capture (`-s`)
- **Logging**: INFO level console logging (`--log-cli-level=INFO`)
- **Warning Filters**: Suppresses common deprecation and runtime warnings

**Sources**: [pyproject.toml:137-148](), [.vscode/settings.json:17-22]()

## Version Control and Artifact Exclusions

The `.gitignore` configuration ensures build artifacts, temporary files, and sensitive data are not committed:

```mermaid
graph TB
    subgraph "Excluded Categories"
        Compiled["Compiled Files<br/>__pycache__/, *.pyc, *.so"]
        Build["Build Artifacts<br/>build/, dist/, *.egg-info/"]
        Test["Test Outputs<br/>.pytest_cache/, .coverage,<br/>htmlcov/, .hypothesis/"]
        Docs["Documentation<br/>docs/_build/"]
        Env["Environments<br/>.venv/, venv/, ENV/"]
        IDE["IDE Files<br/>.idea/, .vscode/settings.local.json"]
        Reports["Generated Reports<br/>*backtest_report*.html,<br/>*backtest_report*.pdf"]
        Data["Data Files<br/>*.xlsx, *.png, *.html"]
    end
    
    subgraph ".gitignore Rules"
        GitIgnore[".gitignore"]
    end
    
    GitIgnore --> Compiled
    GitIgnore --> Build
    GitIgnore --> Test
    GitIgnore --> Docs
    GitIgnore --> Env
    GitIgnore --> IDE
    GitIgnore --> Reports
    GitIgnore --> Data
    
    style GitIgnore fill:#f9f9f9
```

Notable exclusion patterns from [.gitignore:1-120]():

| Pattern | Purpose |
|---------|---------|
| `__pycache__/`, `*.py[cod]`, `*$py.class` | Compiled Python bytecode |
| `build/`, `dist/`, `*.egg-info/` | Package build outputs |
| `.pytest_cache/`, `.coverage`, `htmlcov/` | Testing artifacts |
| `.venv/`, `venv/`, `ENV/` | Virtual environments |
| `docs/_build/` | Sphinx documentation builds |
| `*.xlsx`, `*.html`, `*.png` | Generated data and reports |
| `*backtest_report*.html`, `*backtest_report*.pdf` | Backtest reports (see [Backtest Report Generation](#10.1)) |
| `.spec-workflow/` | CI/CD workflow artifacts |

**Sources**: [.gitignore:1-120]()

## Package Metadata and Distribution

The package metadata in [pyproject.toml:19-36]() defines how CZSC is identified and discovered on PyPI:

```python
[project]
name = "czsc"
dynamic = ["version"]  # Read from czsc/__init__.py
description = "缠中说禅技术分析工具"
readme = "README.md"
license = "Apache-2.0"
authors = [{ name = "zengbin93", email = "zeng_bin8888@163.com" }]
keywords = ["缠论", "技术分析", "A股", "期货", "缠中说禅", "量化", "QUANT", "程序化交易"]
requires-python = ">=3.10"
```

### Python Version Support

CZSC supports **Python 3.10 through 3.13** as specified in [pyproject.toml:36]() and classifiers [pyproject.toml:29-35]():

```python
classifiers = [
    "License :: OSI Approved :: Apache Software License",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
]
```

This wide version range ensures compatibility with both stable enterprise Python (3.10) and cutting-edge releases (3.13).

**Sources**: [pyproject.toml:19-36](), [setup.py:14-35]()

## Installation Methods

CZSC can be installed through multiple package managers, each with different use cases:

```mermaid
graph LR
    subgraph "Installation Methods"
        PyPI["pip install czsc"]
        UV["uv pip install czsc"]
        Dev["pip install -e ."]
        OptDeps["pip install czsc[test,dev,release]"]
    end
    
    subgraph "Package Managers"
        Pip["pip<br/>Standard Python"]
        UVTool["uv<br/>Fast Rust-based"]
    end
    
    subgraph "Installation Types"
        Standard["Standard Installation<br/>Core dependencies only"]
        Optional["With Optional Groups<br/>test/dev/release/all"]
        Editable["Editable Installation<br/>Development mode"]
    end
    
    PyPI --> Pip
    UV --> UVTool
    Dev --> Pip
    OptDeps --> Pip
    
    Pip --> Standard
    UVTool --> Standard
    OptDeps --> Optional
    Dev --> Editable
    
    style UV fill:#f9f9f9
    style Editable fill:#f9f9f9
```

Installation commands:

| Command | Purpose | Use Case |
|---------|---------|----------|
| `pip install czsc` | Standard installation | Production use |
| `pip install czsc[test]` | With testing dependencies | Running test suite |
| `pip install czsc[dev]` | With development tools | Local development |
| `pip install czsc[all]` | All optional dependencies | Full feature set |
| `pip install -e .` | Editable installation | Active development |
| `uv pip install czsc` | Fast installation with uv | Modern development |

The `uv` package manager (configured in [pyproject.toml:81-83]()) provides faster dependency resolution and installation:

```toml
[[tool.uv.index]]
url = "https://pypi.python.org/simple"
default = true
```

**Sources**: [pyproject.toml:81-110](), [requirements.txt:1-31]()

## Development Workflow Integration

The development environment integrates multiple tools for code quality, testing, and analysis:

```mermaid
graph TB
    subgraph "Developer Workstation"
        VSCode["VS Code IDE"]
        Python["Python 3.10+<br/>Virtual Environment"]
    end
    
    subgraph "Code Quality Pipeline"
        Black["black<br/>Code formatting"]
        Isort["isort<br/>Import sorting"]
        Flake8["flake8<br/>Style checking"]
        Ruff["ruff<br/>Fast linting"]
    end
    
    subgraph "Testing Pipeline"
        Pytest["pytest<br/>Test execution"]
        Coverage["pytest-cov<br/>Coverage reporting"]
    end
    
    subgraph "Development Tasks"
        Edit["Edit Code"]
        Format["Format Code"]
        Test["Run Tests"]
        Debug["Debug"]
    end
    
    VSCode --> Python
    Python --> Edit
    
    Edit --> Format
    Format --> Black
    Format --> Isort
    
    Format --> Test
    Test --> Pytest
    Pytest --> Coverage
    
    Black -.->|checks| Flake8
    Isort -.->|checks| Flake8
    Flake8 -.->|faster alternative| Ruff
    
    VSCode -.->|integrated| Pytest
    VSCode -.->|integrated| Debug
    
    style Black fill:#f9f9f9
    style Pytest fill:#f9f9f9
```

The workflow supports both manual and automated code quality enforcement:

1. **Pre-commit Formatting**: Black and isort can be configured as git pre-commit hooks
2. **IDE Integration**: VS Code settings automatically apply formatters on save
3. **CI Validation**: GitHub Actions runs formatters and linters (see [CI/CD Pipeline](#12.3))
4. **Test Integration**: pytest runs automatically in VS Code's test explorer

**Sources**: [.vscode/settings.json:1-25](), [pyproject.toml:92-99](), [pyproject.toml:137-148]()

## Distribution and Publishing

The package can be built and published to PyPI using the `build` and `twine` tools from the `release` optional dependency group:

```mermaid
graph LR
    subgraph "Build Process"
        Source["Source Code<br/>czsc/"]
        BuildCmd["python -m build"]
        SDist["czsc-x.y.z.tar.gz"]
        Wheel["czsc-x.y.z-py3-none-any.whl"]
    end
    
    subgraph "Verification"
        Twine["twine check"]
        Valid["Package Validation"]
    end
    
    subgraph "Publishing"
        TwineUpload["twine upload"]
        TestPyPI["TestPyPI<br/>(staging)"]
        PyPI["PyPI<br/>(production)"]
    end
    
    Source --> BuildCmd
    BuildCmd --> SDist
    BuildCmd --> Wheel
    
    SDist --> Twine
    Wheel --> Twine
    Twine --> Valid
    
    Valid --> TwineUpload
    TwineUpload --> TestPyPI
    TwineUpload --> PyPI
    
    style BuildCmd fill:#f9f9f9
    style PyPI fill:#f9f9f9
```

Release workflow commands:

```bash
# 1. Install release dependencies
pip install czsc[release]

# 2. Build distribution packages
python -m build

# 3. Verify packages
twine check dist/*

# 4. Upload to TestPyPI (staging)
twine upload --repository testpypi dist/*

# 5. Upload to PyPI (production)
twine upload dist/*
```

The `build` tool (specified in [pyproject.toml:102-105]()) creates both source distributions (`.tar.gz`) and wheel packages (`.whl`) following PEP 517 standards.

**Sources**: [pyproject.toml:101-105](), [pyproject.toml:1-4]()

## Conditional Dependency Handling

CZSC implements graceful degradation for optional dependencies, particularly for the Rust-accelerated `rs-czsc` and TA-Lib packages:

```mermaid
graph TB
    subgraph "Import Strategy"
        TryImport["try:<br/>    import rs_czsc"]
        Success["USE_RS = True<br/>Use Rust implementation"]
        Fallback["except ImportError:<br/>    USE_RS = False<br/>Use Python implementation"]
    end
    
    subgraph "TA-Lib Handling"
        TryTALib["try:<br/>    import talib as ta"]
        TASuccess["Use ta-lib functions<br/>SMA=ta.SMA, MACD=ta.MACD"]
        TAFallback["except ImportError:<br/>Use custom implementations<br/>Pure Python versions"]
    end
    
    subgraph "Runtime Selection"
        Check["if USE_RS:"]
        RustPath["Call rs_czsc functions"]
        PyPath["Call Python functions"]
    end
    
    TryImport --> Success
    TryImport --> Fallback
    
    TryTALib --> TASuccess
    TryTALib --> TAFallback
    
    Success --> Check
    Fallback --> Check
    Check --> RustPath
    Check --> PyPath
    
    style Fallback fill:#f9f9f9
    style TAFallback fill:#f9f9f9
```

Example from [czsc/utils/ta.py:442-492]():

```python
try:
    import talib as ta
    SMA = ta.SMA
    EMA = ta.EMA
    MACD = ta.MACD
    # ... additional ta-lib functions
except ImportError:
    print(
        f"ta-lib 没有正确安装，将使用自定义分析函数。建议安装 ta-lib，可以大幅提升计算速度。"
        f"请参考安装教程 https://blog.csdn.net/qaz2134560/article/details/98484091"
    )
    # Python implementations already defined above
```

This pattern ensures CZSC remains functional even when optional performance-enhancing dependencies are unavailable, making it suitable for environments where C extensions or Rust packages cannot be installed.

**Sources**: [czsc/utils/ta.py:442-492](), [czsc/utils/weights_convert.py:1-14]()

## Summary

The CZSC development and deployment system provides:

1. **Modern Packaging**: PEP 517-compliant build system with hatchling, supporting both source and wheel distributions
2. **Flexible Dependencies**: Core dependencies with optional test/dev/release groups, allowing minimal or full installations
3. **Rust Acceleration**: Optional high-performance Rust components through `rs-czsc`, with automatic fallback to Python
4. **Deterministic Builds**: UV lockfile support for reproducible environments across platforms
5. **Development Tooling**: Integrated VS Code configuration with formatting, linting, and testing support
6. **Wide Python Support**: Compatibility with Python 3.10 through 3.13
7. **Graceful Degradation**: Conditional imports for optional dependencies ensure functionality in constrained environments

This infrastructure supports both production deployments and active development workflows while maintaining compatibility with standard Python packaging tools.

**Sources**: [pyproject.toml:1-166](), [setup.py:1-37](), [uv.lock:1-10](), [.gitignore:1-120](), [.vscode/settings.json:1-25](), [.vscode/extensions.json:1-10]()

---

