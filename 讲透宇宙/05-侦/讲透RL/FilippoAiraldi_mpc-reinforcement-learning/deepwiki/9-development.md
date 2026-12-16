<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 9 Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/user-guide/getting-started/installation.rst](docs/user-guide/getting-started/installation.rst)
- [requirements-tests.txt](requirements-tests.txt)

</details>



This page provides information for contributors to the mpcrl library, covering development environment setup, testing infrastructure, code quality tools, and continuous integration workflows. It focuses on the technical aspects of maintaining and contributing to the codebase.

For installation instructions for end users, see [Installation](#1.1). For information about running and understanding the test suite, see [Testing](#9.1). For details about code quality tools and standards, see [Code Quality](#9.2).

## Development Environment Setup

The mpcrl library supports development on Python 3.10+ with specific testing configurations for Python 3.10, 3.11, and 3.12. The development environment requires both runtime dependencies and additional testing dependencies.

### Core Dependencies

The library depends on several key packages for its core functionality:
- `csnlp` for CasADi NLP optimization
- `SciPy` for scientific computing
- `Gymnasium` for reinforcement learning environments  
- `Numba` for just-in-time compilation

### Testing Dependencies

Testing requires additional packages specified in [requirements-tests.txt:1-7]():
- `botorch==0.9.5` for Bayesian optimization testing
- `coverage[toml]>=7.3.2` for code coverage analysis
- `more_itertools==10.2.0` for iterator utilities
- `parameterized>=0.9.0` for parameterized test cases
- `torch==2.4.1` for PyTorch-based components

### Installation for Development

```bash
git clone https://github.com/FilippoAiraldi/mpc-reinforcement-learning.git
cd mpc-reinforcement-learning
pip install -e .
pip install -r requirements-tests.txt
```

Sources: [docs/user-guide/getting-started/installation.rst:28-40](), [requirements-tests.txt:1-7]()

## Development Workflow

The development process follows a structured workflow with automated quality checks and testing at multiple stages.

### Development Process Flow

```mermaid
graph TD
    DEV["Developer"] --> CLONE["git clone repository"]
    CLONE --> INSTALL["pip install -e ."]
    INSTALL --> DEPS["pip install -r requirements-tests.txt"]
    
    subgraph "Local Development"
        DEPS --> CODE["Write/modify code"]
        CODE --> PRECOMMIT["Pre-commit hooks"]
        PRECOMMIT --> COMMIT["git commit"]
        
        subgraph "Pre-commit Checks"
            PRECOMMIT --> TRAILING["trailing-whitespace"]
            PRECOMMIT --> EOF["end-of-file-fixer"] 
            PRECOMMIT --> YAML["check-yaml"]
            PRECOMMIT --> TOML["check-toml"]
            PRECOMMIT --> LARGE["check-added-large-files"]
            PRECOMMIT --> PYUPGRADE["pyupgrade --py39-plus"]
            PRECOMMIT --> AUTOFLAKE["autoflake --remove-imports"]
            PRECOMMIT --> ISORT["isort"]
            PRECOMMIT --> BLACK["black"]
        end
    end
    
    COMMIT --> PUSH["git push"]
    PUSH --> CI["GitHub Actions CI"]
    
    subgraph "CI Pipeline"
        CI --> MATRIX["Matrix: Python 3.10-3.12 × NUMBA_DISABLE_JIT"]
        MATRIX --> INSTALL_CI["Install dependencies"]
        INSTALL_CI --> UNITTEST["coverage run -m unittest"]
        UNITTEST --> COVERAGE["Coverage report"]
        COVERAGE --> PRECOMMIT_CI["pre-commit-ci/lite-action"]
    end
```

Sources: [.pre-commit-config.yaml:10-52](), [.github/workflows/tests.yml:12-58]()

## Pre-commit Hook Configuration

The project uses pre-commit hooks to maintain code quality and consistency. The configuration is defined in [.pre-commit-config.yaml:1-53]().

### Hook Categories

| Hook Type | Tools | Purpose |
|-----------|-------|---------|
| Basic Checks | `trailing-whitespace`, `end-of-file-fixer` | File formatting |
| Syntax Validation | `check-yaml`, `check-toml` | Configuration file validation |
| File Management | `check-added-large-files` | Prevent large file commits |
| Code Modernization | `pyupgrade` | Python 3.9+ syntax updates |
| Import Management | `autoflake`, `isort` | Remove unused imports, sort imports |
| Code Formatting | `black` | Consistent code formatting |
| Testing | `coverage` | Code coverage analysis |

### Pre-commit Configuration Details

The pre-commit setup uses Python 3.10 as the default language version and runs hooks at both `pre-commit` and `pre-push` stages. Key configurations include:

- **File size limit**: 2MB maximum for added files
- **Python version**: Enforces Python 3.9+ syntax via `pyupgrade`
- **Coverage**: Manual stage for comprehensive test coverage
- **Autoflake**: Removes unused imports, variables, and duplicate keys recursively

Sources: [.pre-commit-config.yaml:4-52]()

## Continuous Integration Pipeline

The CI pipeline runs on GitHub Actions and tests multiple Python versions with different Numba JIT configurations.

### CI Matrix Configuration

```mermaid
graph TB
    subgraph "GitHub Actions Trigger"
        PUSH["Push to branch"] --> TRIGGER["CI Trigger"]
        PR["Pull Request"] --> TRIGGER
        TRIGGER --> EXCLUDE["Exclude refs/tags/*"]
    end
    
    subgraph "Test Matrix"
        EXCLUDE --> MATRIX["Matrix Strategy"]
        MATRIX --> PY310["Python 3.10"]
        MATRIX --> PY311["Python 3.11"] 
        MATRIX --> PY312["Python 3.12"]
        
        PY310 --> JIT0_310["NUMBA_DISABLE_JIT=0"]
        PY310 --> JIT1_310["NUMBA_DISABLE_JIT=1"]
        PY311 --> JIT0_311["NUMBA_DISABLE_JIT=0"]
        PY311 --> JIT1_311["NUMBA_DISABLE_JIT=1"]
        PY312 --> JIT0_312["NUMBA_DISABLE_JIT=0"]
        PY312 --> JIT1_312["NUMBA_DISABLE_JIT=1"]
    end
    
    subgraph "Test Execution"
        JIT0_310 --> SETUP["Setup Python + Dependencies"]
        JIT1_310 --> SETUP
        JIT0_311 --> SETUP
        JIT1_311 --> SETUP
        JIT0_312 --> SETUP
        JIT1_312 --> SETUP
        
        SETUP --> UNITTEST_RUN["coverage run -m unittest discover"]
        UNITTEST_RUN --> COVERAGE_XML["coverage xml"]
        COVERAGE_XML --> CODECLIMATE["Code Climate (main branch only)"]
        COVERAGE_XML --> PRECOMMIT_LITE["pre-commit-ci/lite-action"]
    end
```

### Special Branch Handling

The CI pipeline includes special handling for experimental branches that install the latest development version of the `csnlp` dependency:

```bash
git clone -b experimental --single-branch https://github.com/FilippoAiraldi/casadi-nlp.git
pip install ./casadi-nlp
```

This ensures compatibility testing with upcoming versions of core dependencies.

Sources: [.github/workflows/tests.yml:1-59]()

## Testing Infrastructure

### Test Discovery and Execution

Tests are executed using Python's `unittest` framework with coverage analysis:

```bash
coverage run -m unittest discover ./tests 'test_*.py'
```

The test suite is designed to work with and without Numba JIT compilation, controlled by the `NUMBA_DISABLE_JIT` environment variable.

### Coverage Reporting

Code coverage is tracked using the `coverage` package with TOML configuration support. Coverage reports are generated in XML format for integration with Code Climate on the main branch.

### Test Environment Matrix

| Python Version | NUMBA_DISABLE_JIT | Purpose |
|----------------|-------------------|---------|
| 3.10, 3.11, 3.12 | 0 | Test with JIT compilation enabled |
| 3.10, 3.11, 3.12 | 1 | Test with JIT compilation disabled |

This matrix ensures the library works correctly in both high-performance (JIT-enabled) and debugging (JIT-disabled) environments.

Sources: [.github/workflows/tests.yml:44-48](), [.pre-commit-config.yaml:45-52]()

## Code Quality Standards

The project enforces strict code quality standards through automated tools:

### Formatting and Style
- **Black**: Consistent code formatting with default settings
- **isort**: Import statement organization and sorting
- **pyupgrade**: Modern Python syntax enforcement (3.9+)

### Code Analysis
- **autoflake**: Removes unused imports and variables
- **mypy**: Static type checking (configuration in `.mypy.ini`)
- **pre-commit hooks**: Comprehensive quality checks

### File Management
- **File size limits**: 2MB maximum for version control efficiency
- **Trailing whitespace**: Automatic removal
- **End-of-file fixers**: Consistent file endings
- **YAML/TOML validation**: Configuration file integrity

The combination of these tools ensures consistent, maintainable code across all contributions.

Sources: [.pre-commit-config.yaml:20-42]()

---

