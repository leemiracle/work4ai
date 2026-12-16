<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tf-slim · page 7 Development & Contributing · fetched 2026-11-24 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [pip_pkg.sh](pip_pkg.sh)
- [tests_release.sh](tests_release.sh)
- [tf_slim/PRINCIPLES.md](tf_slim/PRINCIPLES.md)
- [tf_slim/metrics/classification_test.py](tf_slim/metrics/classification_test.py)

</details>



This document provides comprehensive information for developers who want to contribute to tf-slim, including development workflows, testing procedures, release processes, and code organization standards. 

For information about using tf-slim's features, see the core library documentation starting with [Overview](#1). For details about the internal package structure, see [Package Architecture](#7.1).

## Development Environment Setup

tf-slim follows standard Python development practices with additional Docker-based testing for release validation. The project uses `setup.py` for both development and release workflows.

### Development Workflow

```mermaid
graph TB
    subgraph "Development Environment"
        LOCAL["Local Development"]
        VENV["Virtual Environment<br/>virtualenv recommended"]
        SETUP["setup.py<br/>Package configuration"]
    end
    
    subgraph "Testing Pipeline"
        UNIT["Unit Tests<br/>python setup.py test"]
        DOCKER["Docker Testing<br/>tests_release.sh"]
        TF_VERSIONS["Multiple TF Versions<br/>latest, nightly"]
    end
    
    subgraph "Code Quality"
        LINT["Code Linting"]
        FORMAT["Code Formatting"]
        REVIEW["Code Review"]
    end
    
    LOCAL --> VENV
    VENV --> SETUP
    SETUP --> UNIT
    UNIT --> DOCKER
    DOCKER --> TF_VERSIONS
    
    LOCAL --> LINT
    LINT --> FORMAT
    FORMAT --> REVIEW
    
    REVIEW --> UNIT
```

**Development Environment Setup Process**

```mermaid
graph LR
    subgraph "Setup Steps"
        CLONE["git clone<br/>tf-slim repo"]
        VENV_CREATE["python -m venv<br/>tf_slim_env"]
        ACTIVATE["source tf_slim_env/bin/activate"]
        INSTALL_TF["pip install tensorflow"]
        INSTALL_DEV["pip install -e ."]
    end
    
    subgraph "Validation"
        RUN_TESTS["python setup.py test"]
        IMPORT_TEST["python -c 'import tf_slim'"]
    end
    
    CLONE --> VENV_CREATE
    VENV_CREATE --> ACTIVATE
    ACTIVATE --> INSTALL_TF
    INSTALL_TF --> INSTALL_DEV
    INSTALL_DEV --> RUN_TESTS
    RUN_TESTS --> IMPORT_TEST
```

Sources: [CONTRIBUTING.md:33-42]()

## Testing Framework

tf-slim employs a comprehensive testing strategy covering unit tests, integration tests, and release validation across multiple TensorFlow versions.

### Test Execution Pipeline

The testing framework consists of several layers, from individual unit tests to full release validation:

| Test Level | Command | Purpose | Scope |
|------------|---------|---------|-------|
| Unit Tests | `python setup.py test` | Individual module testing | Local development |
| Docker Tests | `bash tests_release.sh` | Cross-version validation | Release preparation |
| Integration | Import validation | Package integrity | Post-installation |

### Test Structure and Patterns

tf-slim tests follow consistent patterns demonstrated in the classification metrics tests:

```mermaid
graph TB
    subgraph "Test Organization"
        BASE_CLASS["test.TestCase<br/>Base test class"]
        SETUP_MODULE["setUpModule()<br/>tf.disable_eager_execution()"]
        TEST_METHODS["Individual test methods<br/>testAccuracy1D, testF1Score"]
    end
    
    subgraph "Test Patterns"
        SESSION["self.cached_session()<br/>Session management"]
        PLACEHOLDERS["array_ops.placeholder<br/>Input tensors"]
        FEED_DICT["feed_dict<br/>Test data"]
        ASSERTIONS["self.assertEqual<br/>Result validation"]
    end
    
    subgraph "Test Categories"
        BASIC["Basic functionality<br/>Happy path tests"]
        EDGE["Edge cases<br/>Error conditions"]
        DTYPES["Data type variations<br/>int32, int64, bool, string"]
        WEIGHTED["Weighted operations<br/>Sample weights"]
    end
    
    BASE_CLASS --> SETUP_MODULE
    SETUP_MODULE --> TEST_METHODS
    TEST_METHODS --> SESSION
    SESSION --> PLACEHOLDERS
    PLACEHOLDERS --> FEED_DICT
    FEED_DICT --> ASSERTIONS
    
    TEST_METHODS --> BASIC
    TEST_METHODS --> EDGE
    TEST_METHODS --> DTYPES
    TEST_METHODS --> WEIGHTED
```

### Release Testing Infrastructure

The `tests_release.sh` script implements a comprehensive release validation process:

```mermaid
graph LR
    subgraph "Docker Environment"
        TF_LATEST["tensorflow/tensorflow:latest"]
        TF_NIGHTLY["tensorflow/tensorflow:nightly"]
    end
    
    subgraph "Test Execution (run_tests)"
        SETUP_TEST["python setup.py test"]
        BUILD_WHEEL["./pip_pkg.sh wheel_path"]
        INSTALL_WHEEL["pip install tf_slim*.whl"]
        IMPORT_TEST["python -c 'import tf_slim'"]
        COPY_WHEEL["cp wheel to repo root"]
    end
    
    TF_LATEST --> SETUP_TEST
    TF_NIGHTLY --> SETUP_TEST
    SETUP_TEST --> BUILD_WHEEL
    BUILD_WHEEL --> INSTALL_WHEEL
    INSTALL_WHEEL --> IMPORT_TEST
    IMPORT_TEST --> COPY_WHEEL
```

**Key Testing Scripts:**
- `run_tests()` function executes the complete test suite [tests_release.sh:42-63]()
- Creates temporary directories for wheel building [tests_release.sh:44]()
- Validates package imports from installed wheel [tests_release.sh:57]()

Sources: [tests_release.sh:15-69](), [tf_slim/metrics/classification_test.py:35-37](), [CONTRIBUTING.md:25-43]()

## Release Process & Packaging

tf-slim uses a two-stage release process involving package building and validation across multiple TensorFlow versions.

### Package Building Pipeline

The `pip_pkg.sh` script handles the core package building functionality:

```mermaid
graph TB
    subgraph "Input Validation"
        CHECK_ARGS["Check argument count<br/>[[ $# -lt 1 ]]"]
        USAGE_MSG["Display usage message<br/>pip_pkg /path/to/destination"]
    end
    
    subgraph "Path Resolution"
        CREATE_DEST["mkdir -p destination"]
        RESOLVE_PATH["dirname and cd/pwd<br/>Absolute path resolution"]
        PLATFORM_DETECT["uname -s | tr 'A-Z' 'a-z'"]
    end
    
    subgraph "Package Creation"
        BDIST_WHEEL["python setup.py bdist_wheel"]
        UNIVERSAL_FLAG["--universal flag"]
        DIST_DIR["--dist-dir destination"]
        STDOUT_REDIRECT[">/dev/null"]
    end
    
    CHECK_ARGS --> USAGE_MSG
    CHECK_ARGS --> CREATE_DEST
    CREATE_DEST --> RESOLVE_PATH
    RESOLVE_PATH --> PLATFORM_DETECT
    PLATFORM_DETECT --> BDIST_WHEEL
    BDIST_WHEEL --> UNIVERSAL_FLAG
    UNIVERSAL_FLAG --> DIST_DIR
    DIST_DIR --> STDOUT_REDIRECT
```

### Release Validation Workflow

The complete release process integrates testing and packaging:

```mermaid
graph TB
    subgraph "Pre-Release Testing"
        LOCAL_TESTS["Local unit tests<br/>python setup.py test"]
        CODE_REVIEW["Code review process<br/>Pull request approval"]
    end
    
    subgraph "Docker-Based Validation"
        TF_LATEST_TEST["Docker run with<br/>tensorflow:latest"]
        TF_NIGHTLY_TEST["Docker run with<br/>tensorflow:nightly"]
        CROSS_VERSION["Multi-version compatibility"]
    end
    
    subgraph "Package Generation"
        WHEEL_BUILD["Wheel file creation<br/>tf_slim*.whl"]
        INSTALL_TEST["Installation validation<br/>Clean environment test"]
        IMPORT_VALIDATION["Import test<br/>from temp directory"]
    end
    
    subgraph "Release Artifacts"
        WHEEL_COPY["Copy to repo root<br/>For PyPI upload"]
        RELEASE_READY["Release-ready package"]
    end
    
    LOCAL_TESTS --> CODE_REVIEW
    CODE_REVIEW --> TF_LATEST_TEST
    CODE_REVIEW --> TF_NIGHTLY_TEST
    TF_LATEST_TEST --> CROSS_VERSION
    TF_NIGHTLY_TEST --> CROSS_VERSION
    CROSS_VERSION --> WHEEL_BUILD
    WHEEL_BUILD --> INSTALL_TEST
    INSTALL_TEST --> IMPORT_VALIDATION
    IMPORT_VALIDATION --> WHEEL_COPY
    WHEEL_COPY --> RELEASE_READY
```

**Key Release Commands:**
- Docker testing: `docker run --rm -v $(pwd):/workspace --workdir /workspace tensorflow/tensorflow:latest bash tests_release.sh` [tests_release.sh:25-28]()
- Package building: `./pip_pkg.sh ${WHEEL_PATH}/` [tests_release.sh:51]()
- Installation validation: `pip install ${WHEEL_PATH}/tf_slim*.whl` [tests_release.sh:53]()

Sources: [tests_release.sh:17-69](), [pip_pkg.sh:15-45]()

## Contribution Guidelines

tf-slim follows Google's open source contribution standards with specific requirements for code quality and testing.

### Contribution Requirements

| Requirement | Description | Validation |
|-------------|-------------|------------|
| **CLA** | Contributor License Agreement | Required for all submissions |
| **Unit Tests** | All code paths must be tested | `python setup.py test` passes |
| **Code Review** | All submissions require review | Pull request approval process |
| **Bug Fixes Only** | No new features accepted | Focus on stability and maintenance |

### Pull Request Process

```mermaid
graph LR
    subgraph "Pre-Submission"
        ISSUE["Open GitHub issue<br/>Discuss proposed changes"]
        BRANCH["Create feature branch<br/>from main"]
        IMPLEMENT["Implement changes<br/>with tests"]
    end
    
    subgraph "Submission Process"
        PR["Create pull request<br/>with description"]
        REVIEW_REQ["Request code review<br/>from maintainers"]
        CI_CHECKS["Automated CI checks<br/>test suite execution"]
    end
    
    subgraph "Approval Process"
        REVIEW_APPROVAL["Review approval<br/>from maintainers"]
        INTERNAL_MERGE["Internal VCS merge<br/>Google's internal system"]
        GITHUB_SYNC["Automatic GitHub sync<br/>with original author credit"]
    end
    
    ISSUE --> BRANCH
    BRANCH --> IMPLEMENT
    IMPLEMENT --> PR
    PR --> REVIEW_REQ
    PR --> CI_CHECKS
    REVIEW_REQ --> REVIEW_APPROVAL
    CI_CHECKS --> REVIEW_APPROVAL
    REVIEW_APPROVAL --> INTERNAL_MERGE
    INTERNAL_MERGE --> GITHUB_SYNC
```

### Code Standards and Testing

All contributions must include comprehensive unit tests following the established patterns:

**Test Requirements:**
- Unit tests for all code paths [CONTRIBUTING.md:27]()
- Tests must use `tf.compat.v1` compatibility layer [tf_slim/metrics/classification_test.py:23]()
- Session management via `self.cached_session()` [tf_slim/metrics/classification_test.py:42]()
- Proper setup with `setUpModule()` to disable eager execution [tf_slim/metrics/classification_test.py:35-36]()

**Code Quality Standards:**
- Follow existing code patterns and style
- Include appropriate error handling and input validation
- Document public APIs with clear docstrings
- Maintain backward compatibility

Sources: [CONTRIBUTING.md:1-56](), [CODE_OF_CONDUCT.md:1-94](), [tf_slim/metrics/classification_test.py:35-50]()

## Development Infrastructure

tf-slim maintains a clean development environment with proper dependency management and build tooling.

### Repository Organization

The development infrastructure uses standard Python packaging with additional release automation:

```mermaid
graph TB
    subgraph "Root Level Scripts"
        TESTS_RELEASE["tests_release.sh<br/>Docker-based testing"]
        PIP_PKG["pip_pkg.sh<br/>Package building"]
        SETUP_PY["setup.py<br/>Package configuration"]
    end
    
    subgraph "Configuration Files"
        GITIGNORE[".gitignore<br/>Version control exclusions"]
        LICENSE_FILE["LICENSE<br/>Apache 2.0 license"]
        CONTRIBUTING_MD["CONTRIBUTING.md<br/>Contributor guidelines"]
    end
    
    subgraph "Development Artifacts"
        PYCACHE["__pycache__/<br/>Python bytecode"]
        BUILD_DIR["_python_build/<br/>Build artifacts"]
        PIP_TEST["pip_test/<br/>Testing directory"]
        WHEELS["*.whl files<br/>Distribution packages"]
    end
    
    TESTS_RELEASE --> SETUP_PY
    PIP_PKG --> SETUP_PY
    GITIGNORE --> PYCACHE
    GITIGNORE --> BUILD_DIR
    GITIGNORE --> PIP_TEST
    GITIGNORE --> WHEELS
```

**Excluded Development Files:**
- Python bytecode: `*.pyc`, `__pycache__` [.gitignore:6-7]()
- Build artifacts: `/_python_build` [.gitignore:5]()
- Testing directories: `/pip_test` [.gitignore:4]()
- IDE configurations: `.vscode/` [.gitignore:9]()

Sources: [.gitignore:1-10](), [tests_release.sh:1-69](), [pip_pkg.sh:1-45]()

---

