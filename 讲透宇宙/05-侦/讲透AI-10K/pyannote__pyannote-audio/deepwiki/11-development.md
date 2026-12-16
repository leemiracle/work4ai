<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 11 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [setup.py](setup.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)

</details>



## Purpose and Scope

This page provides an overview of the development infrastructure for pyannote-audio contributors. It covers the package build system, testing framework, code quality tools, and general development workflow. For detailed information on specific topics, see:
- [Environment Setup](#11.1) for dependency installation and development environment configuration
- [Testing](#11.2) for test execution and continuous integration details
- [Code Quality and Pre-commit Hooks](#11.3) for code formatting and linting configuration

This page is intended for developers who want to contribute to pyannote-audio or understand how the codebase is maintained.

---

## Development Workflow Overview

The pyannote-audio development process follows a structured workflow that ensures code quality, consistency, and reproducibility. The workflow integrates several automated tools that run at different stages of development.

```mermaid
flowchart TD
    Developer["Developer<br/>Code Changes"]
    
    subgraph "Pre-Commit Stage"
        PreCommitHooks["pre-commit hooks<br/>.pre-commit-config.yaml"]
        Black["black<br/>Code formatting"]
        Isort["isort<br/>Import sorting"]
        Flake8["flake8<br/>Linting"]
        OtherHooks["Other checks<br/>trailing-whitespace<br/>check-yaml<br/>etc."]
    end
    
    subgraph "Commit & Push"
        GitCommit["git commit"]
        GitPush["git push"]
    end
    
    subgraph "CI/CD Pipeline"
        TestRunner["pytest<br/>Unit & Integration Tests"]
        NotebookTest["papermill<br/>Notebook Execution"]
        BuildCheck["setup.py<br/>Package Build Validation"]
    end
    
    subgraph "Package Distribution"
        VersionGen["Version Generation<br/>version.txt → version.py"]
        SetupPy["setup.py<br/>Package Build"]
        Distribution["PyPI Distribution<br/>pip install pyannote.audio"]
    end
    
    Developer --> PreCommitHooks
    PreCommitHooks --> Black
    PreCommitHooks --> Isort
    PreCommitHooks --> Flake8
    PreCommitHooks --> OtherHooks
    
    Black --> GitCommit
    Isort --> GitCommit
    Flake8 --> GitCommit
    OtherHooks --> GitCommit
    
    GitCommit --> GitPush
    GitPush --> TestRunner
    GitPush --> NotebookTest
    GitPush --> BuildCheck
    
    TestRunner --> VersionGen
    NotebookTest --> VersionGen
    BuildCheck --> VersionGen
    
    VersionGen --> SetupPy
    SetupPy --> Distribution
```

**Development Workflow**

Sources: [.pre-commit-config.yaml:1-41](), [tests/test_run_notebooks.py:1-17](), [setup.py:1-65]()

---

## Package Build System

The pyannote-audio package uses a standard Python setuptools-based build system with custom versioning logic. The build process is defined in [setup.py:1-65]() and handles dependency management, version generation, and package metadata.

### Build Process Components

| Component | File | Purpose |
|-----------|------|---------|
| Package Configuration | `setup.py` | Defines package metadata, dependencies, and build process |
| Version Source | `version.txt` | Contains base version number |
| Generated Version | `pyannote/audio/version.py` | Auto-generated file with final version string |
| Dependencies | `requirements.txt` | Lists all package dependencies |
| Namespace | `pyannote` | Package uses namespace packages |

### Version Generation Mechanism

The build system generates version information dynamically based on the environment and build context:

```mermaid
flowchart LR
    VersionTxt["version.txt<br/>Base version"]
    BuildVersion["BUILD_VERSION<br/>Environment variable"]
    SHA["Git SHA<br/>Commit hash"]
    
    VersionLogic{{"Version Logic<br/>setup.py:30-33"}}
    
    GeneratedVersion["pyannote/audio/version.py<br/>__version__ string"]
    
    VersionTxt --> VersionLogic
    BuildVersion --> VersionLogic
    SHA --> VersionLogic
    
    VersionLogic -->|"If BUILD_VERSION set"| GeneratedVersion
    VersionLogic -->|"Else: base + SHA"| GeneratedVersion
    
    GeneratedVersion --> SetupTools["setuptools.setup<br/>Package building"]
```

**Version Generation Flow**

The version generation logic works as follows:

1. Read base version from [version.txt:1]()
2. Check for `BUILD_VERSION` environment variable [setup.py:30-31]()
3. If set, use `BUILD_VERSION` as the final version
4. Otherwise, append Git SHA (if available) to base version [setup.py:32-33]()
5. Write final version to [pyannote/audio/version.py:1]() [setup.py:38-39]()

This mechanism allows for reproducible builds in CI/CD while supporting local development builds with commit information.

Sources: [setup.py:21-39]()

### Package Metadata and Dependencies

The package configuration defines essential metadata and dependency requirements:

**Package Metadata** [setup.py:42-64]():
- **Name**: `pyannote.audio`
- **Namespace**: Uses `pyannote` namespace package [setup.py:44]()
- **License**: MIT License (see [LICENSE:1-22]())
- **Python Support**: Python 3.9, 3.10, 3.11 [setup.py:59-61]()
- **Classification**: Beta status, Science/Research audience [setup.py:55-62]()

**Dependency Management**:
- Runtime dependencies are read from [requirements.txt:1]() [setup.py:11-12]()
- Requires setuptools >= 38.3 for proper namespace package support [setup.py:14-18]()
- All dependencies installed via `install_requires` parameter [setup.py:47]()

Sources: [setup.py:42-64](), [LICENSE:1-22]()

---

## Testing Infrastructure

The testing infrastructure ensures code correctness and prevents regressions. Tests are executed using pytest with additional notebook validation using papermill.

### Test Types and Organization

```mermaid
flowchart TB
    TestSuite["Test Suite"]
    
    subgraph "Unit Tests"
        PytestTests["pytest tests<br/>tests/ directory"]
    end
    
    subgraph "Integration Tests"
        NotebookTests["Notebook Tests<br/>test_run_notebooks.py"]
        Papermill["papermill<br/>Notebook Execution Engine"]
    end
    
    subgraph "Test Discovery"
        GlobPattern["glob pattern<br/>**/notebook/**/*.ipynb"]
        NotebookFiles["Jupyter Notebooks<br/>.ipynb files"]
    end
    
    TestSuite --> PytestTests
    TestSuite --> NotebookTests
    
    NotebookTests --> GlobPattern
    GlobPattern --> NotebookFiles
    NotebookFiles --> Papermill
    
    Papermill --> ExecutionResult{{"Execution<br/>Success?"}}
    ExecutionResult -->|"Pass"| Success["Test Pass"]
    ExecutionResult -->|"Fail"| Failure["Exception with<br/>notebook name"]
```

**Testing Architecture**

### Notebook Testing

Notebooks are tested using papermill to ensure tutorial code remains functional. The test implementation in [tests/test_run_notebooks.py:1-17]() provides validation that all notebooks execute without errors:

**Test Function**: `test_can_run_notebooks` [tests/test_run_notebooks.py:6-16]()
- Searches for all notebooks matching pattern `**/notebook/**/*.ipynb` [tests/test_run_notebooks.py:8]()
- Executes each notebook using papermill [tests/test_run_notebooks.py:11-13]()
- Uses `/dev/null` as output to avoid creating test artifacts [tests/test_run_notebooks.py:12]()
- Wraps exceptions to identify which notebook failed [tests/test_run_notebooks.py:14-16]()

**Example Tested Notebook**: The [notebook/sharing.ipynb:1-80]() demonstrates training, saving, and loading models, which is validated by the test suite.

Sources: [tests/test_run_notebooks.py:1-17](), [notebook/sharing.ipynb:1-80]()

---

## Code Quality Standards

Code quality is enforced through automated tools configured in the pre-commit hook system. These tools run before each commit to ensure consistency.

### Pre-commit Hook Configuration

The pre-commit configuration defines a series of checks that run automatically:

**Code Formatting Tools** [.pre-commit-config.yaml:9-20]():
- **black** (v22.3.0): Automatic code formatting [.pre-commit-config.yaml:10-13]()
- **isort** (v5.12.0): Import statement sorting with black profile [.pre-commit-config.yaml:16-20]()

**Linting and Validation** [.pre-commit-config.yaml:23-40]():
- **flake8**: Python linting with specific ignores [.pre-commit-config.yaml:39-40]()
  - Ignored codes: `E203,E501,F811,E712,W503`
- **trailing-whitespace**: Removes trailing whitespace [.pre-commit-config.yaml:26]()
- **check-ast**: Validates Python syntax [.pre-commit-config.yaml:29]()
- **check-json**: Validates JSON files [.pre-commit-config.yaml:30]()
- **check-yaml**: Validates YAML files [.pre-commit-config.yaml:33]()
- **check-merge-conflict**: Detects merge conflict markers [.pre-commit-config.yaml:31]()
- **debug-statements**: Finds debug statements [.pre-commit-config.yaml:34]()
- **end-of-file-fixer**: Ensures files end with newline [.pre-commit-config.yaml:35]()

### Ignored Patterns

Development artifacts and generated files are excluded from version control via [.gitignore:1-92]():

**Generated Files**:
- `pyannote/audio/version.py`: Auto-generated version file [.gitignore:88]()
- `__pycache__/`, `*.pyc`: Python bytecode [.gitignore:2-4]()
- `*.egg-info/`, `dist/`, `build/`: Distribution artifacts [.gitignore:24-26]()

**Development Artifacts**:
- `.ipynb_checkpoints`: Jupyter notebook checkpoints [.gitignore:63]()
- `lightning_logs/`: PyTorch Lightning training logs [.gitignore:85]()
- `notebooks`, `experiments`: Local development directories [.gitignore:65-67]()

**IDE and Tool Files**:
- `.idea/`: PyCharm configuration [.gitignore:76]()
- `.vscode/`: Visual Studio Code configuration [.gitignore:83]()
- `.mypy_cache/`: Type checking cache [.gitignore:82]()

Sources: [.pre-commit-config.yaml:1-41](), [.gitignore:1-92]()

---

## Build and Distribution Process

The complete build and distribution process transforms source code into an installable package:

```mermaid
flowchart TD
    SourceCode["Source Code<br/>pyannote/audio/"]
    RequirementsTxt["requirements.txt<br/>Dependencies"]
    VersionTxt["version.txt<br/>Version number"]
    ReadmeMd["README.md<br/>Documentation"]
    
    SetupScript["setup.py"]
    
    VersionGen["Generate version.py<br/>setup.py:36-39"]
    ReadDeps["Read dependencies<br/>setup.py:11-12"]
    ReadReadme["Read README<br/>setup.py:8-9"]
    
    SetupConfig["Setup Configuration<br/>name, packages,<br/>install_requires, etc."]
    
    FindPackages["find_packages()<br/>setup.py:46"]
    
    BuildProcess["setuptools.setup<br/>setup.py:42-64"]
    
    DistFiles["Distribution Files<br/>sdist, wheel"]
    
    PyPI["PyPI<br/>Package Index"]
    
    SourceCode --> SetupScript
    RequirementsTxt --> ReadDeps
    VersionTxt --> VersionGen
    ReadmeMd --> ReadReadme
    
    ReadDeps --> SetupConfig
    VersionGen --> SetupConfig
    ReadReadme --> SetupConfig
    FindPackages --> SetupConfig
    
    SetupScript --> SetupConfig
    SetupConfig --> BuildProcess
    
    BuildProcess --> DistFiles
    DistFiles --> PyPI
```

**Build and Distribution Pipeline**

### Package Finding Strategy

The package uses `find_packages()` [setup.py:46]() to automatically discover all packages within the `pyannote` namespace. This ensures that all submodules are included in the distribution without manual enumeration.

### Namespace Package Support

pyannote-audio uses namespace packages [setup.py:44]() to allow multiple `pyannote.*` packages to coexist:
- `pyannote.audio` (this package)
- `pyannote.database` (data protocols - separate package)
- `pyannote.core` (data structures - separate package)
- `pyannote.metrics` (evaluation metrics - separate package)

This design allows modular installation where users can install only the components they need.

Sources: [setup.py:1-65]()

---

## Development Dependencies vs Runtime Dependencies

The development environment requires additional tools beyond the runtime dependencies:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Runtime** | Listed in `requirements.txt` | Required for package functionality |
| **Development** | pre-commit, black, isort, flake8 | Code quality and formatting |
| **Testing** | pytest, papermill | Test execution and validation |
| **Documentation** | Not specified in provided files | API documentation generation |
| **Build** | setuptools >= 38.3 | Package building and distribution |

The distinction between runtime and development dependencies allows users to install a minimal package while developers get the full toolkit needed for contributions.

Sources: [setup.py:11-18](), [.pre-commit-config.yaml:1-41](), [tests/test_run_notebooks.py:1-17]()

---

## Next Steps

For detailed information on specific development topics:

- **[Environment Setup](#11.1)**: Instructions for installing development dependencies and configuring your local environment
- **[Testing](#11.2)**: Comprehensive guide to running tests, including pytest and notebook validation
- **[Code Quality and Pre-commit Hooks](#11.3)**: Detailed configuration and usage of code quality tools

Contributors should also review:
- **[Training Workflow](#8.1)**: Understanding the model training process for testing changes to training infrastructure
- **[Pipeline Overview](#4.1)**: Core system architecture for understanding integration points
- **[Task Framework](#3.2)**: Task abstractions for testing new task implementations

---

