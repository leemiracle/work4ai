<!-- source: DeepWiki mcp.deepwiki.com · repo foundryzero/binder-trace · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [binder_trace/.gitignore](binder_trace/.gitignore)

</details>



## Purpose and Scope

This document provides an overview of the development workflow for contributing to binder-trace. It covers the general contribution process, code quality standards, repository organization, and testing approach. For detailed instructions on specific topics, refer to:

- [Development Environment Setup](#8.1) - Python installation, dependencies, and local setup
- [Code Quality Tools](#8.2) - Linters, formatters, and automated checks
- [Release Process](#8.3) - Publishing releases to PyPI

## Contributing Overview

binder-trace is an open-source project that welcomes contributions. The development workflow follows standard GitHub practices with automated quality checks to maintain code consistency and reliability. All contributions must pass style checks and tests before being merged.

**Key Principles:**
- Python 3.9+ compatibility required
- Automated code formatting with `black`
- Type hints validated by `mypy`
- Import ordering enforced by `isort`
- Multi-version testing via `tox`

Sources: [README.md:14-16]()

## Development Workflow

The standard contribution workflow progresses through local development, automated validation, and peer review before changes are merged into the main branch.

### Contribution Process Flow

```mermaid
flowchart TD
    Start["Fork Repository<br/>on GitHub"]
    Clone["Clone Fork<br/>git clone"]
    Branch["Create Feature Branch<br/>git checkout -b feature-name"]
    Setup["Setup Development Environment<br/>See #8.1"]
    Develop["Make Code Changes"]
    Local["Run Local Checks<br/>black, isort, flake8, mypy"]
    Test["Run Tests<br/>tox -e py39,py310,..."]
    Commit["Commit Changes<br/>git commit"]
    Push["Push to Fork<br/>git push origin feature-name"]
    PR["Open Pull Request<br/>to main repository"]
    CI["Automated CI Checks<br/>.github/workflows/style.yml"]
    Review["Code Review<br/>by maintainers"]
    Merge["Merge to Main"]
    Release["Automated Release<br/>.github/workflows/publish.yml"]
    
    Start --> Clone
    Clone --> Branch
    Branch --> Setup
    Setup --> Develop
    Develop --> Local
    Local -->|"Fixes needed"| Develop
    Local -->|"Pass"| Test
    Test -->|"Failures"| Develop
    Test -->|"Pass"| Commit
    Commit --> Push
    Push --> PR
    PR --> CI
    CI -->|"Failures"| Develop
    CI -->|"Pass"| Review
    Review -->|"Changes requested"| Develop
    Review -->|"Approved"| Merge
    Merge --> Release
```

**Key Steps:**

1. **Fork and Clone**: Create your own fork of the repository and clone it locally
2. **Branch**: Create a feature branch for your changes
3. **Develop**: Make your code changes following project conventions
4. **Local Validation**: Run formatters and linters before committing
5. **Test**: Execute the test suite across supported Python versions
6. **Push and PR**: Push to your fork and open a pull request
7. **CI Validation**: Automated checks run via GitHub Actions
8. **Review**: Maintainers review code and provide feedback
9. **Merge**: Approved changes are merged to main

Sources: [README.md:19-44](), Diagram 4 from architecture overview

## Repository Structure

Understanding the repository organization helps navigate the codebase and identify where different types of changes should be made.

### Directory Organization

```mermaid
graph TD
    Root["Repository Root"]
    BinderTrace["binder_trace/<br/>Main Package"]
    Structs["structs/<br/>Android Definitions"]
    JS["js/<br/>Frida Hooks"]
    GHActions[".github/workflows/<br/>CI/CD Pipelines"]
    Config["Configuration Files<br/>.isort.cfg, .mypy.ini, etc"]
    Tests["Test Files<br/>tox.ini"]
    Docs["Documentation<br/>README.md, STRUCTURES.md"]
    
    Root --> BinderTrace
    Root --> Structs
    Root --> JS
    Root --> GHActions
    Root --> Config
    Root --> Tests
    Root --> Docs
    
    BinderTrace --> MainPy["__main__.py<br/>CLI entry"]
    BinderTrace --> GeneratorPy["generator.py<br/>Frida injector"]
    BinderTrace --> ParsingPy["parsing.py<br/>Message handler"]
    BinderTrace --> ParcelPy["parcel.py<br/>Parcel parser"]
    BinderTrace --> StructsPy["parsedParcel.py<br/>Data structures"]
    BinderTrace --> OverridesPy["overrides.py<br/>Custom parsers"]
    
    Structs --> Android9["android-9.0.0_r1/"]
    Structs --> Android10["android-10.0.0_r1/"]
    Structs --> Android11["android-11.0.0_r1/"]
    Structs --> Android12["android-12.0.0_r1/"]
    Structs --> Android13["android-13.0.0_r1/"]
    Structs --> Android14["android-14.0.0_r1/"]
    
    JS --> InterceptJS["interceptbinder.js<br/>Native hooks"]
    
    GHActions --> StyleYML["style.yml<br/>Quality checks"]
    GHActions --> PublishYML["publish.yml<br/>PyPI publishing"]
```

| Directory/File | Purpose |
|----------------|---------|
| `binder_trace/` | Core Python package containing all parsing and UI logic |
| `binder_trace/__main__.py` | CLI entry point and argument parsing |
| `binder_trace/generator.py` | Frida injection and process attachment |
| `binder_trace/parsing.py` | Message parsing orchestration |
| `binder_trace/parcel.py` | Low-level Parcel deserialization |
| `binder_trace/overrides.py` | Custom Parcelable handlers |
| `binder_trace/js/` | JavaScript hooks for Frida injection |
| `structs/` | Version-specific Android structure definitions |
| `.github/workflows/` | GitHub Actions CI/CD pipeline definitions |
| `tox.ini` | Multi-version Python testing configuration |
| `.isort.cfg`, `.mypy.ini` | Tool-specific configuration files |

Sources: [.gitignore:1-25](), [binder_trace/.gitignore:1-42]()

## Code Quality Standards

binder-trace enforces strict code quality standards through automated tooling. All code must pass these checks before being merged.

### Quality Tool Chain

```mermaid
flowchart LR
    Code["Python Source<br/>Code"]
    
    subgraph "Formatting"
        Isort["isort<br/>Import ordering<br/>.isort.cfg"]
        Black["black<br/>Code formatting<br/>line length: 100"]
    end
    
    subgraph "Linting"
        Flake8["flake8<br/>Style violations<br/>PEP 8 compliance"]
        Mypy["mypy<br/>Type checking<br/>.mypy.ini"]
        Pylint["pylint<br/>Code analysis<br/>Optional"]
    end
    
    subgraph "Testing"
        Tox["tox<br/>Multi-version tests<br/>Python 3.9-3.13"]
    end
    
    subgraph "CI Pipeline"
        StyleYML["style.yml<br/>GitHub Actions<br/>Automated checks"]
    end
    
    Code --> Isort
    Code --> Black
    Code --> Flake8
    Code --> Mypy
    Code --> Pylint
    Code --> Tox
    
    Isort --> StyleYML
    Black --> StyleYML
    Flake8 --> StyleYML
    Mypy --> StyleYML
    Tox --> StyleYML
    
    StyleYML --> Pass["✓ Pass<br/>Ready for review"]
    StyleYML --> Fail["✗ Fail<br/>Fix required"]
```

**Tool Summary:**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Automatic code formatting | Line length: 100, enforced |
| `isort` | Import statement ordering | Profile: black, configured in `.isort.cfg` |
| `flake8` | PEP 8 style checking | Standard rules with project-specific ignores |
| `mypy` | Static type checking | Strict mode, configuration in `.mypy.ini` |
| `pylint` | Advanced code analysis | Optional, additional checks |
| `tox` | Multi-version testing | Tests Python 3.9, 3.10, 3.11, 3.12, 3.13 |

All checks run automatically on pull requests via GitHub Actions. See [Code Quality Tools](#8.2) for detailed configuration and usage instructions.

Sources: Diagram 4 from architecture overview, [README.md:14-16]()

## Python Version Support

binder-trace maintains compatibility across multiple Python versions to support diverse development and deployment environments.

**Supported Versions:**
- Python 3.9 (minimum)
- Python 3.10
- Python 3.11
- Python 3.12
- Python 3.13 (current)

The `tox` configuration ensures all code changes work correctly across this version range. When contributing, consider compatibility implications of language features and standard library changes.

Sources: [README.md:14-16]()

## Testing Strategy

The project uses `tox` for automated testing across multiple Python versions. Tests ensure that code changes don't break existing functionality and work correctly in all supported environments.

### Test Execution

```mermaid
flowchart TD
    Dev["Developer<br/>Local Machine"]
    ToxIni["tox.ini<br/>Configuration"]
    
    subgraph "Test Environments"
        Py39["py39<br/>Python 3.9"]
        Py310["py310<br/>Python 3.10"]
        Py311["py311<br/>Python 3.11"]
        Py312["py312<br/>Python 3.12"]
        Py313["py313<br/>Python 3.13"]
    end
    
    subgraph "CI Server"
        GHActions["GitHub Actions<br/>style.yml"]
    end
    
    Report["Test Results<br/>Pass/Fail Report"]
    
    Dev -->|"tox"| ToxIni
    ToxIni --> Py39
    ToxIni --> Py310
    ToxIni --> Py311
    ToxIni --> Py312
    ToxIni --> Py313
    
    Py39 --> Report
    Py310 --> Report
    Py311 --> Report
    Py312 --> Report
    Py313 --> Report
    
    GHActions -->|"Runs same checks"| ToxIni
```

**Running Tests Locally:**

Run all test environments:
```bash
tox
```

Run specific Python version:
```bash
tox -e py39
```

Run specific environments:
```bash
tox -e py39,py310,py313
```

Tests execute the same checks that run in CI, so passing tests locally indicates your PR will likely pass automated checks.

Sources: [.gitignore:21-23](), [binder_trace/.gitignore:37-38](), Diagram 4 from architecture overview

## Ignored Files and Artifacts

The `.gitignore` configurations prevent temporary files and build artifacts from being committed to version control.

**Common Ignored Patterns:**

| Pattern | Description |
|---------|-------------|
| `__pycache__/`, `*.pyc`, `*.pyo` | Python bytecode cache files |
| `.venv/`, `venv/` | Virtual environment directories |
| `.tox/` | Tox test environment artifacts |
| `*.egg-info/` | Python package metadata |
| `build/`, `dist/` | Package build output |
| `binder_trace-log*` | Runtime log files |
| `.vscode/` | Editor-specific settings |
| `.tox-info.json` | Tox metadata |

These patterns ensure clean repository state and prevent conflicts from environment-specific files.

Sources: [.gitignore:1-25](), [binder_trace/.gitignore:1-42]()

## CI/CD Pipeline

GitHub Actions automates quality checks and release publishing. Two primary workflows manage the development lifecycle:

### CI Workflow Architecture

```mermaid
flowchart TB
    subgraph "Trigger Events"
        Push["Push to Branch"]
        PR["Pull Request"]
        Tag["Tag Push<br/>v*.*.*"]
    end
    
    subgraph "style.yml Workflow"
        Checkout1["Checkout Code"]
        Setup1["Setup Python"]
        InstallDeps["Install Dependencies"]
        RunIsort["Run isort"]
        RunBlack["Run black"]
        RunFlake8["Run flake8"]
        RunMypy["Run mypy"]
        RunTox["Run tox<br/>py39-py313"]
    end
    
    subgraph "publish.yml Workflow"
        Checkout2["Checkout Code"]
        Setup2["Setup Python"]
        BuildWheel["Build Wheel<br/>setup.py bdist_wheel"]
        PublishPyPI["Publish to PyPI<br/>Trusted Publishing"]
        CreateRelease["Create GitHub Release<br/>Upload Artifact"]
    end
    
    Push --> Checkout1
    PR --> Checkout1
    Checkout1 --> Setup1
    Setup1 --> InstallDeps
    InstallDeps --> RunIsort
    RunIsort --> RunBlack
    RunBlack --> RunFlake8
    RunFlake8 --> RunMypy
    RunMypy --> RunTox
    
    Tag --> Checkout2
    Checkout2 --> Setup2
    Setup2 --> BuildWheel
    BuildWheel --> PublishPyPI
    BuildWheel --> CreateRelease
    
    RunTox --> PassFail{"All Checks<br/>Pass?"}
    PassFail -->|"Yes"| MergeReady["✓ Ready to Merge"]
    PassFail -->|"No"| FixRequired["✗ Fix Required"]
```

**Workflow Files:**

- `.github/workflows/style.yml` - Runs on every push and PR, validates code quality
- `.github/workflows/publish.yml` - Runs on version tags, publishes to PyPI

The CI pipeline ensures all merged code meets quality standards and releases are automatically published. See [Release Process](#8.3) for details on creating releases.

Sources: Diagram 4 from architecture overview

## Development Best Practices

Follow these guidelines when contributing to binder-trace:

### Code Style
- Run `black` and `isort` before committing
- Use type hints for function parameters and return values
- Follow PEP 8 conventions (enforced by `flake8`)
- Keep lines under 100 characters

### Structure Definitions
- Android version-specific structures live in `structs/android-X.X.X_rXX/`
- Each version requires separate structure files
- See [Adding Structure Support](#6.4) for adding new Android versions

### Override Handlers
- Complex Parcelable types may require custom parsing logic
- Place custom handlers in `binder_trace/overrides.py`
- See [Override System](#6.2) for implementation patterns

### Commit Messages
- Use clear, descriptive commit messages
- Reference issue numbers when applicable
- Keep commits focused on single logical changes

### Pull Requests
- Provide clear description of changes
- Reference related issues
- Ensure all CI checks pass before requesting review
- Respond to review feedback promptly

Sources: [README.md:14-16]()

## Next Steps

To start contributing:

1. See [Development Environment Setup](#8.1) for local setup instructions
2. Review [Code Quality Tools](#8.2) for detailed tool configuration
3. Understand the [Release Process](#8.3) if you're a maintainer

For architecture and implementation details, refer to:
- [Architecture Overview](#4) - System design and component interaction
- [Core Components](#5) - Implementation of major subsystems
- [Structure Definition System](#6) - Android version compatibility

Sources: README.md, architecture diagrams

---

