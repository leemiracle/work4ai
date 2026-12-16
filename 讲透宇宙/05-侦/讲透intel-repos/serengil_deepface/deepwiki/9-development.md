<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 9 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [deepface/models/__init__.py](deepface/models/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides an overview of the development practices, setup procedures, and quality standards for contributors to the DeepFace project. It covers the development environment configuration, code quality requirements, and essential workflows for making changes to the codebase.

For detailed information about specific development aspects, see:
- Testing framework and test execution: [Testing](#9.1)
- Continuous integration and automated workflows: [CI/CD Pipeline](#9.2)
- Contribution process and code style guidelines: [Contributing Guidelines](#9.3)

---

## Development Environment Setup

DeepFace requires Python 3.7 or higher and uses `setuptools` for package management. The project can be installed in development mode to allow real-time testing of code changes.

### Python Version Requirements

The package is configured to support Python 3.7 and above, as specified in [setup.py:35]():

```python
python_requires=">=3.7"
```

### Installing from Source

To set up a development environment, clone the repository and install the package with its dependencies:

```bash
git clone https://github.com/serengil/deepface.git
cd deepface
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing code changes to take effect immediately without reinstallation.

### Core Dependencies

The project's dependencies are managed in [requirements.txt:1-18](), which includes:

| Category | Dependencies | Purpose |
|----------|--------------|---------|
| **Core Libraries** | `numpy>=1.14.0`, `pandas>=0.23.4`, `Pillow>=5.2.0` | Data processing and image handling |
| **Deep Learning** | `tensorflow>=1.9.0`, `keras>=2.2.0` | Neural network frameworks |
| **Computer Vision** | `opencv-python>=4.5.5.64`, `mtcnn>=0.1.0`, `retina-face>=0.0.14` | Image processing and face detection |
| **Web Service** | `Flask>=1.1.2`, `flask_cors>=4.0.1`, `gunicorn>=20.1.0` | REST API functionality |
| **Utilities** | `requests>=2.27.1`, `gdown>=3.10.1`, `tqdm>=4.30.0`, `fire>=0.4.0` | HTTP requests, file downloads, progress bars, CLI |
| **Security** | `lightphe>=0.0.15`, `lightdsa>=0.0.3` | Cryptographic operations |
| **Configuration** | `python-dotenv>=1.0.1` | Environment variable management |

**Sources:** [requirements.txt:1-18](), [setup.py:35]()

---

## Package Configuration

### Package Metadata

The package is configured through [setup.py:13-38]() using `setuptools`. Key configuration elements include:

- **Package Name:** `deepface`
- **Version:** Loaded from `package_info.json`
- **Author:** Sefik Ilkin Serengil
- **License:** MIT
- **Description:** "A Lightweight Face Recognition and Facial Attribute Analysis Framework (Age, Gender, Emotion, Race) for Python"

### Entry Points

The package defines a console script entry point at [setup.py:32-34]():

```python
entry_points={
    "console_scripts": ["deepface = deepface.DeepFace:cli"],
}
```

This creates the `deepface` command-line interface, which calls the `cli` function in the `DeepFace` module.

### Package Discovery

The setup uses `setuptools.find_packages()` at [setup.py:26]() to automatically discover all Python packages in the repository. This includes:
- `deepface` - Core module
- `deepface.models` - Model implementations
- `deepface.modules` - Functional modules
- `deepface.commons` - Shared utilities
- `api` - REST API implementation

**Sources:** [setup.py:13-38](), [setup.py:32-34]()

---

## Code Quality Standards

DeepFace enforces strict code quality standards through automated linting, type checking, and code formatting tools.

### Linting with Pylint

The project requires a pylint score of **10.0** or higher. This is enforced both in the CI pipeline [.github/workflows/tests.yml:42-43]() and in the Makefile [Makefile:8]():

```bash
pylint --fail-under=10 deepface/
```

Pylint checks for:
- Code errors and potential bugs
- Code style violations
- Code complexity issues
- Unused variables and imports
- Documentation completeness

### Type Checking with MyPy

MyPy is used for static type checking to catch type-related errors before runtime. The type check is executed via [.github/workflows/tests.yml:62-63]():

```bash
mypy deepface/
```

The project uses MyPy version 1.14.1 for consistency across environments.

### Code Formatting with Black

Black is the standard code formatter for the project. The CI pipeline includes Black in the linting job [.github/workflows/tests.yml:39](), ensuring consistent code formatting across all contributions.

### Quality Tool Versions

| Tool | Version | Purpose |
|------|---------|---------|
| `pylint` | 2.15.10 | Code linting with score ≥10 requirement |
| `mypy` | 1.14.1 | Static type checking |
| `black` | latest | Code formatting |
| `pytest` | latest | Test execution |
| `pytest-cov` | latest | Coverage reporting |

**Development Workflow: Quality Checks**

```mermaid
graph LR
    Developer["Developer<br/>Makes Code Changes"]
    LocalCheck["Local Quality Check<br/>make lint"]
    
    Pylint["Pylint<br/>Score ≥ 10.0"]
    MyPy["MyPy<br/>Type Check"]
    Black["Black<br/>Format Check"]
    
    LocalTest["Local Tests<br/>make test"]
    
    Commit["Git Commit<br/>& Push"]
    
    Developer --> LocalCheck
    LocalCheck --> Pylint
    LocalCheck --> MyPy
    LocalCheck --> Black
    
    Pylint --> LocalTest
    MyPy --> LocalTest
    Black --> LocalTest
    
    LocalTest --> Commit
    
    Commit --> CI["CI/CD Pipeline<br/>GitHub Actions"]
```

**Sources:** [.github/workflows/tests.yml:42-43](), [.github/workflows/tests.yml:62-63](), [.github/workflows/tests.yml:39](), [Makefile:8]()

---

## Development Commands

The project provides a `Makefile` with common development commands for efficient workflow management.

### Available Make Commands

| Command | Action | Details |
|---------|--------|---------|
| `make test` | Run unit tests | Executes pytest in `tests/unit` directory |
| `make integration-test` | Run integration tests | Executes pytest in `tests/integration` directory |
| `make lint` | Run linters | Executes both pylint and mypy |
| `make coverage` | Generate coverage report | Installs pytest-cov and runs coverage analysis |

### Unit Test Execution

The unit test command is defined at [Makefile:1-2]():

```bash
cd tests/unit && python -m pytest . -s --disable-warnings
```

The `-s` flag enables stdout/stderr output during tests, and `--disable-warnings` suppresses deprecation warnings for cleaner output.

### Linting Execution

The lint command combines both pylint and mypy checks at [Makefile:7-8]():

```bash
python -m pylint deepface/ --fail-under=10 && mypy deepface/
```

This ensures both code quality and type correctness before committing changes.

### Coverage Reporting

The coverage command installs the coverage tool and generates a report at [Makefile:10-11]():

```bash
pip install pytest-cov && cd tests/unit && python -m pytest --cov=deepface
```

This produces a coverage report showing which parts of the codebase are exercised by the test suite.

**Development Command Workflow**

```mermaid
graph TB
    subgraph "Makefile Commands"
        MakeTest["make test<br/>Unit Tests"]
        MakeIntTest["make integration-test<br/>Integration Tests"]
        MakeLint["make lint<br/>Quality Check"]
        MakeCov["make coverage<br/>Coverage Report"]
    end
    
    subgraph "Test Execution"
        UnitDir["tests/unit/<br/>Directory"]
        IntDir["tests/integration/<br/>Directory"]
        Pytest["pytest<br/>Test Runner"]
    end
    
    subgraph "Quality Tools"
        PylintTool["pylint deepface/<br/>--fail-under=10"]
        MyPyTool["mypy deepface/<br/>Type Check"]
    end
    
    subgraph "Coverage Tools"
        PytestCov["pytest-cov<br/>Coverage Plugin"]
        CovReport["Coverage Report<br/>HTML/Terminal"]
    end
    
    MakeTest --> UnitDir
    MakeIntTest --> IntDir
    UnitDir --> Pytest
    IntDir --> Pytest
    
    MakeLint --> PylintTool
    MakeLint --> MyPyTool
    
    MakeCov --> PytestCov
    PytestCov --> UnitDir
    UnitDir --> CovReport
```

**Sources:** [Makefile:1-11]()

---

## CI/CD Integration

The project uses GitHub Actions for continuous integration, automatically running quality checks and tests on every push and pull request. The CI pipeline is defined in [.github/workflows/tests.yml:1-88]() and consists of three sequential jobs:

### CI Pipeline Jobs

1. **Linting Job** ([.github/workflows/tests.yml:24-43]())
   - Runs on Ubuntu with Python 3.8
   - Installs pylint 2.15.10 and black
   - Requires pylint score ≥ 10

2. **Type Check Job** ([.github/workflows/tests.yml:44-63]())
   - Depends on successful linting
   - Installs mypy 1.14.1
   - Performs static type analysis

3. **Unit Tests Job** ([.github/workflows/tests.yml:64-86]())
   - Depends on successful type checking
   - Installs pytest and flask 2.0.2 (for test compatibility)
   - Executes all unit tests with warnings disabled

### Trigger Conditions

The CI pipeline is triggered by changes to specific paths [.github/workflows/tests.yml:5-21]():

- `.github/workflows/tests.yml` - Workflow configuration
- `deepface/**` - Core module changes
- `tests/**` - Test changes
- `api/**` - REST API changes
- `requirements.txt` - Dependency changes
- `.gitignore`, `setup.py` - Configuration changes

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Git Push<br/>to Repository"]
        PR["Pull Request<br/>Created/Updated"]
    end
    
    subgraph "GitHub Actions Workflow"
        PathFilter["Path Filter<br/>deepface/**, tests/**,<br/>api/**, etc."]
        
        Job1["Job 1: Linting<br/>Python 3.8"]
        Job2["Job 2: Type Check<br/>Python 3.8"]
        Job3["Job 3: Unit Tests<br/>Python 3.8"]
    end
    
    subgraph "Linting Steps"
        Setup1["Setup Python 3.8"]
        InstallPylint["Install pylint==2.15.10<br/>Install black"]
        RunPylint["pylint --fail-under=10<br/>deepface/"]
    end
    
    subgraph "Type Check Steps"
        Setup2["Setup Python 3.8"]
        InstallMyPy["Install mypy==1.14.1"]
        RunMyPy["mypy deepface/"]
    end
    
    subgraph "Test Steps"
        Setup3["Setup Python 3.8"]
        InstallPytest["Install pytest<br/>Install flask==2.0.2"]
        RunTests["pytest tests/unit/<br/>-s --disable-warnings"]
    end
    
    Push --> PathFilter
    PR --> PathFilter
    
    PathFilter --> Job1
    Job1 --> Job2
    Job2 --> Job3
    
    Job1 --> Setup1 --> InstallPylint --> RunPylint
    Job2 --> Setup2 --> InstallMyPy --> RunMyPy
    Job3 --> Setup3 --> InstallPytest --> RunTests
```

**Sources:** [.github/workflows/tests.yml:1-88](), [.github/workflows/tests.yml:24-43](), [.github/workflows/tests.yml:44-63](), [.github/workflows/tests.yml:64-86]()

---

## Development Workflow Summary

The typical development workflow for contributing to DeepFace follows these steps:

1. **Environment Setup**
   - Install Python 3.7+
   - Clone repository
   - Install in development mode: `pip install -e .`

2. **Make Code Changes**
   - Implement features or fixes
   - Follow existing code patterns
   - Add type hints for new functions

3. **Local Quality Checks**
   - Run `make lint` to verify code quality
   - Fix any pylint or mypy issues
   - Ensure score remains ≥ 10

4. **Local Testing**
   - Run `make test` for unit tests
   - Run `make integration-test` for integration tests
   - Run `make coverage` to check test coverage

5. **Commit and Push**
   - Commit changes with descriptive messages
   - Push to GitHub
   - CI pipeline automatically runs all checks

6. **Pull Request Review**
   - Create pull request if all checks pass
   - Address reviewer feedback
   - Merge after approval

**Complete Development Cycle**

```mermaid
graph TB
    Start["Start Development"]
    
    Setup["Setup Environment<br/>pip install -e ."]
    
    Code["Write Code<br/>Add Features/Fixes"]
    
    TypeHints["Add Type Hints<br/>for MyPy"]
    
    LocalLint["Run make lint<br/>pylint + mypy"]
    
    LocalTest["Run make test<br/>Unit Tests"]
    
    Coverage["Run make coverage<br/>Check Coverage"]
    
    Fix["Fix Issues"]
    
    Commit["Git Commit<br/>& Push"]
    
    CI["CI Pipeline<br/>GitHub Actions"]
    
    CILint["CI: Linting Job<br/>pylint ≥ 10"]
    CIType["CI: Type Check Job<br/>mypy analysis"]
    CITest["CI: Unit Tests Job<br/>pytest execution"]
    
    Pass{"All Checks<br/>Pass?"}
    
    PR["Create Pull Request"]
    
    Review["Code Review"]
    
    Merge["Merge to Main"]
    
    Start --> Setup
    Setup --> Code
    Code --> TypeHints
    TypeHints --> LocalLint
    
    LocalLint --> Fix
    LocalLint --> LocalTest
    
    LocalTest --> Fix
    LocalTest --> Coverage
    
    Coverage --> Fix
    Coverage --> Commit
    
    Commit --> CI
    CI --> CILint
    CILint --> CIType
    CIType --> CITest
    CITest --> Pass
    
    Pass -->|No| Fix
    Pass -->|Yes| PR
    
    PR --> Review
    Review --> Fix
    Review --> Merge
```

**Sources:** [setup.py:35](), [Makefile:1-11](), [.github/workflows/tests.yml:1-88]()

---

## Tool Integration and Configuration

### Dependency Installation Strategy

The CI pipeline and local development use different Flask versions for compatibility:

- **CI Tests:** Flask 2.0.2 with Werkzeug 2.0.2 ([.github/workflows/tests.yml:81]())
  - Required for form data handling in test suite
  - Prevents errors with file uploads in Flask 3

- **Production:** Flask ≥1.1.2 ([requirements.txt:10]())
  - Latest stable version for production deployments

### Python Version Strategy

All CI jobs use Python 3.8 ([.github/workflows/tests.yml:28,49,69]()), providing a balance between:
- Modern Python features
- Broad compatibility (package supports Python ≥3.7)
- Stable test environment

**Sources:** [.github/workflows/tests.yml:81](), [requirements.txt:10](), [.github/workflows/tests.yml:28,49,69]()

---

## Package Models Directory

The package includes a `deepface/models/` directory for model implementations. This directory is automatically discovered by `setuptools.find_packages()` and contains model architecture definitions for face detection, recognition, and demographic analysis.

The `__init__.py` file ([deepface/models/__init__.py:1]()) is intentionally empty, serving only to mark the directory as a Python package.

**Sources:** [deepface/models/__init__.py:1](), [setup.py:26]()

---

## Summary

DeepFace maintains high code quality through:

- **Automated Quality Enforcement:** Pylint score ≥10, MyPy type checking, Black formatting
- **Comprehensive Testing:** Unit and integration test suites with pytest
- **CI/CD Pipeline:** Three-stage GitHub Actions workflow (lint → type-check → test)
- **Development Tools:** Makefile commands for common tasks
- **Version Control:** Specific tool versions for reproducibility

For implementation details, see:
- [Testing](#9.1) for test framework and coverage
- [CI/CD Pipeline](#9.2) for GitHub Actions configuration
- [Contributing Guidelines](#9.3) for code style and contribution process

---

