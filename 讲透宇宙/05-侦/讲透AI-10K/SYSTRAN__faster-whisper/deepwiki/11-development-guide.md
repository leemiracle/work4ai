<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.conversion.txt](requirements.conversion.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides guidance for contributors who want to develop, test, and contribute to the faster-whisper codebase. It covers the development environment setup, code quality standards, testing procedures, and the CI/CD pipeline. 

For installation instructions as an end-user, see [Installation](#2). For usage examples, see [Usage Guide](#8). For API implementation details, see [Core Transcription System](#4).

---

## Overview

The faster-whisper project follows modern Python development practices with automated testing, code formatting, and continuous integration. The development workflow is designed to maintain high code quality while making contributions straightforward.

### Development Environment Structure

```mermaid
graph TB
    subgraph "Local Development Environment"
        REPO["Repository Clone"]
        EDITABLE["Editable Install<br/>pip install -e .[dev]"]
        VENV["Virtual Environment<br/>(Recommended)"]
    end
    
    subgraph "Development Dependencies"
        BLACK["black==23.*<br/>Code Formatting"]
        ISORT["isort==5.*<br/>Import Sorting"]
        FLAKE8["flake8==6.*<br/>Linting"]
        PYTEST["pytest==7.*<br/>Testing"]
    end
    
    subgraph "Project Structure"
        SETUP["setup.py<br/>Package Definition"]
        REQUIREMENTS["requirements.txt<br/>Runtime Dependencies"]
        REQ_CONV["requirements.conversion.txt<br/>Model Conversion"]
        TESTS["tests/<br/>Test Suite"]
        SRC["faster_whisper/<br/>Source Code"]
    end
    
    subgraph "Code Quality Workflow"
        WRITE["Write Code"]
        FORMAT["Format<br/>black + isort"]
        LINT["Lint<br/>flake8"]
        TEST["Test<br/>pytest"]
        COMMIT["Commit"]
    end
    
    REPO --> VENV
    VENV --> EDITABLE
    EDITABLE --> BLACK
    EDITABLE --> ISORT
    EDITABLE --> FLAKE8
    EDITABLE --> PYTEST
    
    SETUP --> EDITABLE
    REQUIREMENTS --> EDITABLE
    REQ_CONV --> EDITABLE
    
    WRITE --> FORMAT
    FORMAT --> LINT
    LINT --> TEST
    TEST --> COMMIT
    COMMIT --> WRITE
```

**Sources:** [setup.py:1-67](), [CONTRIBUTING.md:1-32]()

---

## Development Workflow

The typical development cycle follows these steps:

| Step | Command | Purpose | Automated in CI |
|------|---------|---------|----------------|
| **1. Clone** | `git clone https://github.com/SYSTRAN/faster-whisper.git` | Get repository | N/A |
| **2. Install** | `pip install -e .[dev]` | Editable install with dev tools | ✓ |
| **3. Code** | Edit files in `faster_whisper/` | Make changes | N/A |
| **4. Format** | `black .` | Auto-format code | ✓ |
| **5. Sort** | `isort .` | Organize imports | ✓ |
| **6. Lint** | `flake8 .` | Check style issues | ✓ |
| **7. Test** | `pytest tests/` | Run test suite | ✓ |
| **8. Commit** | `git commit` | Save changes | N/A |
| **9. Push** | `git push` | Upload to GitHub | N/A |
| **10. PR** | Create pull request | Request review | Triggers CI |

**Sources:** [CONTRIBUTING.md:1-32](), [.github/workflows/ci.yml:1-91]()

---

## Package Configuration

### Setup.py Structure

The [setup.py:1-67]() file defines the package metadata and dependencies:

```mermaid
graph LR
    subgraph "setup.py Components"
        METADATA["Package Metadata<br/>name, version, license"]
        DEPS["Dependencies"]
        EXTRAS["Extras"]
        CONFIG["Configuration"]
    end
    
    subgraph "Dependency Groups"
        INSTALL["install_requires<br/>requirements.txt"]
        CONV["conversion<br/>requirements.conversion.txt"]
        DEV["dev<br/>black, flake8, isort, pytest"]
    end
    
    subgraph "Version Management"
        VERSION_PY["faster_whisper/version.py<br/>__version__"]
        README["README.md<br/>Long Description"]
    end
    
    METADATA --> VERSION_PY
    METADATA --> README
    
    DEPS --> INSTALL
    EXTRAS --> CONV
    EXTRAS --> DEV
    
    CONFIG --> METADATA
    CONFIG --> DEPS
    CONFIG --> EXTRAS
```

Key configuration elements:

- **Version**: Extracted from [faster_whisper/version.py]() via [setup.py:14-19]()
- **Long Description**: Read from `README.md` at [setup.py:8-11]()
- **Python Requirements**: `>=3.9` specified at [setup.py:54]()
- **Classifiers**: Python 3.9, 3.10, 3.11 support at [setup.py:48-50]()

**Sources:** [setup.py:1-67]()

---

## CI/CD Pipeline

### GitHub Actions Workflow

The [.github/workflows/ci.yml:1-91]() file defines three sequential jobs:

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH_MASTER["Push to master"]
        PUSH_TAG["Push tag v*"]
        PR["Pull Request"]
    end
    
    subgraph "Job 1: check-code-format"
        SETUP1["Setup Python 3.9"]
        INSTALL1["pip install -e .[dev]"]
        BLACK_CHECK["black --check ."]
        ISORT_CHECK["isort --check-only ."]
        FLAKE8_CHECK["flake8 ."]
    end
    
    subgraph "Job 2: run-tests"
        SETUP2["Setup Python 3.9"]
        INSTALL2["pip install -e .[dev]"]
        PYTEST_RUN["pytest -v tests/"]
    end
    
    subgraph "Job 3: build-and-push-package"
        SETUP3["Setup Python 3.9"]
        BUILD["python setup.py sdist bdist_wheel"]
        PUSH_PYPI["PyPI Publish<br/>(tags only)"]
    end
    
    PUSH_MASTER --> SETUP1
    PUSH_TAG --> SETUP1
    PR --> SETUP1
    
    SETUP1 --> INSTALL1
    INSTALL1 --> BLACK_CHECK
    BLACK_CHECK --> ISORT_CHECK
    ISORT_CHECK --> FLAKE8_CHECK
    
    FLAKE8_CHECK --> SETUP2
    SETUP2 --> INSTALL2
    INSTALL2 --> PYTEST_RUN
    
    PYTEST_RUN --> SETUP3
    SETUP3 --> BUILD
    BUILD --> PUSH_PYPI
    
    PUSH_TAG -.triggers.-> PUSH_PYPI
```

#### Job Details

**Job 1: Code Format Checks** ([.github/workflows/ci.yml:14-42]())
- Runs on every push and PR
- Validates code formatting with `black --check`
- Validates import ordering with `isort --check-only`
- Validates code style with `flake8`
- Uses `if: ${{ always() }}` at line 39 to ensure flake8 runs even if isort fails

**Job 2: Test Suite** ([.github/workflows/ci.yml:44-63]())
- Depends on code format passing
- Runs `pytest -v tests/` with verbose output
- Executes all tests in the `tests/` directory

**Job 3: Build and Publish** ([.github/workflows/ci.yml:65-91]())
- Only runs if both previous jobs pass (`needs: [check-code-format, run-tests]` at line 67)
- Builds source distribution and wheel
- Publishes to PyPI only when pushing tags starting with `v` (line 86)
- Uses `PYPI_API_TOKEN` secret for authentication (line 90)

**Sources:** [.github/workflows/ci.yml:1-91]()

---

## Development Dependencies

### Core Dev Tools

The `dev` extra in [setup.py:58-63]() installs four critical tools:

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| **black** | `23.*` | Code formatter (PEP 8 compliant) | Runs with defaults |
| **isort** | `5.*` | Import statement sorter | Runs with defaults |
| **flake8** | `6.*` | Style guide enforcer | Runs with defaults |
| **pytest** | `7.*` | Test framework | Runs on `tests/` directory |

### Tool Execution Order

```mermaid
graph LR
    A["Developer<br/>Writes Code"] --> B["black .<br/>Auto-format"]
    B --> C["isort .<br/>Sort imports"]
    C --> D["flake8 .<br/>Check style"]
    D --> E["pytest tests/<br/>Run tests"]
    E --> F["git commit"]
    F --> G["git push"]
    G --> H["GitHub Actions<br/>Validates"]
```

The order matters:
1. **black** reformats code automatically
2. **isort** reorganizes imports (may conflict with manual ordering)
3. **flake8** validates final code (does not modify)
4. **pytest** ensures functionality

**Sources:** [setup.py:58-63](), [CONTRIBUTING.md:23-29]()

---

## Installation Methods

### Standard Development Install

The recommended approach uses editable mode with dev extras:

```bash
git clone https://github.com/SYSTRAN/faster-whisper.git
cd faster-whisper/
pip install -e .[dev]
```

This command:
- Installs the package in editable mode (`-e` flag)
- Includes all runtime dependencies from [requirements.txt]()
- Includes dev tools (black, isort, flake8, pytest)
- Links the source directory so changes are immediately reflected

**Source:** [CONTRIBUTING.md:10-12]()

### Additional Installation Options

For model conversion capabilities:

```bash
pip install -e .[dev,conversion]
```

This adds dependencies from [requirements.conversion.txt:1-2](), specifically `transformers[torch]>=4.23`, which is needed to convert Hugging Face Whisper models to CTranslate2 format.

**Sources:** [setup.py:28-30](), [requirements.conversion.txt:1-2]()

---

## Code Quality Standards

### Formatting Rules

The project enforces strict code formatting:

**Black Configuration:**
- Default line length (88 characters)
- String quote normalization
- Runs with `.` to format entire project
- No custom configuration file

**Isort Configuration:**
- Default profile
- Alphabetically sorted imports within sections
- Runs with `.` to sort entire project
- No custom configuration file

**Flake8 Checks:**
- PEP 8 compliance
- Line length limits
- Unused imports
- Naming conventions
- Runs with `.` to check entire project

### Pre-Commit Validation

Before creating a pull request, run these commands locally:

```bash
# Format code
black .

# Sort imports
isort .

# Check style
flake8 .

# Run tests
pytest tests/
```

These exact commands are replicated in CI at [.github/workflows/ci.yml:30-41]() and [.github/workflows/ci.yml:60-62]().

**Sources:** [CONTRIBUTING.md:23-29](), [.github/workflows/ci.yml:30-41]()

---

## Testing Infrastructure

### Test Execution

Tests are run using pytest with verbose output:

```bash
pytest -v tests/
```

The `-v` flag enables verbose output, showing individual test names and their pass/fail status. This same command runs in CI at [.github/workflows/ci.yml:61-62]().

### Test Location

All tests are located in the `tests/` directory at the repository root. The pytest discovery mechanism automatically finds and executes:
- Files matching `test_*.py`
- Functions matching `test_*`
- Classes matching `Test*`

**Sources:** [CONTRIBUTING.md:17-21](), [.github/workflows/ci.yml:60-62]()

---

## Release Process

### Version Management

Releases are triggered by pushing Git tags:

```mermaid
graph LR
    A["Update version.py"] --> B["Commit changes"]
    B --> C["git tag v1.2.3"]
    C --> D["git push origin v1.2.3"]
    D --> E["GitHub Actions<br/>Triggered"]
    E --> F["Run Tests"]
    F --> G["Build Package"]
    G --> H["Publish to PyPI"]
```

The version number is stored in `faster_whisper/version.py` and read by [setup.py:14-19](). The tag must start with `v` to trigger PyPI publishing (checked at [.github/workflows/ci.yml:86]()).

### Build Artifacts

The CI creates two distribution formats at [.github/workflows/ci.yml:82-83]():
- **Source Distribution** (`sdist`): `.tar.gz` file
- **Wheel Distribution** (`bdist_wheel`): `.whl` file

Both are published to PyPI using `pypa/gh-action-pypi-publish` with token authentication.

**Sources:** [.github/workflows/ci.yml:65-91](), [setup.py:14-19]()

---

## License

The project is licensed under the MIT License as defined in [LICENSE:1-22](). This permissive license allows:
- Commercial use
- Modification
- Distribution
- Private use

With the requirement to include the copyright notice and license text in all copies.

**Sources:** [LICENSE:1-22]()

---

## Related Documentation

For detailed information on specific development topics:
- **[Development Setup](#11.1)**: Detailed environment setup instructions
- **[Testing](#11.2)**: Test structure, writing tests, test data
- **[Code Quality and Style](#11.3)**: Deep dive into formatting rules
- **[Contributing Guidelines](#11.4)**: Pull request workflow, code review
- **[Packaging and CI/CD](#11.5)**: Package structure, MANIFEST.in, release details

For installation as an end-user, see [Installation](#2).

---

