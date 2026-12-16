<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 8 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [docs/conf.py](docs/conf.py)
- [docs/guide/install.rst](docs/guide/install.rst)
- [docs/index.rst](docs/index.rst)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [panda_gym/version.txt](panda_gym/version.txt)
- [setup.py](setup.py)
- [test/envs_test.py](test/envs_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)
- [test/seed_test.py](test/seed_test.py)

</details>



This page provides an overview of the development infrastructure for contributors to panda-gym. It covers the development environment setup, quality assurance pipeline, test suite organization, and continuous integration workflow.

For detailed information about specific aspects:
- Test suite structure and CI/CD pipeline details: see [Testing Infrastructure](#8.1)
- Sphinx configuration and documentation generation: see [Documentation System](#8.2)
- Package metadata, dependencies, and PyPI publishing: see [Package Distribution](#8.3)

## Development Environment Setup

The development environment requires additional dependencies beyond the standard installation. The package provides an `extras_require` section in `setup.py` that installs all development tools:

```bash
git clone https://github.com/qgallouedec/panda-gym/
cd panda-gym
pip install -e .[develop]
```

This installs the package in editable mode (`-e`) and adds the development dependencies defined in [setup.py:24-25]().

| Tool | Purpose | Version/Config |
|------|---------|----------------|
| `pytest-cov` | Test execution and coverage reporting | Used with `--cov` flag |
| `black` | Code formatting | Line length: 127 |
| `isort` | Import sorting | Line length: 127, profile: black |
| `pytype` | Static type checking | Runs on `panda_gym/` directory |
| `sphinx` | Documentation generation | See [Documentation System](#8.2) |
| `sphinx-rtd-theme` | Documentation theme | Read the Docs theme |

**Sources:** [setup.py:24-26](), [.github/workflows/build.yml:48-70]()

## Quality Assurance Pipeline

### Diagram: Development Tools and Their Execution Context

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer"]
        LOCAL_TEST["pytest<br/>Local Testing"]
        LOCAL_FORMAT["black + isort<br/>Manual Formatting"]
        LOCAL_TYPE["pytype<br/>Optional Type Check"]
        LOCAL_DOCS["make html<br/>Local Doc Build"]
    end
    
    subgraph "CI Pipeline (GitHub Actions)"
        subgraph "All Matrix Combinations"
            MATRIX["4 OS × 4 Python versions<br/>15 total combinations"]
            PYTEST["pytest --cov<br/>Test Execution"]
            COVERAGE_XML["coverage.xml<br/>Coverage Report"]
        end
        
        subgraph "Ubuntu 3.10 Only"
            ARTIFACT["Upload Artifact<br/>coverage-report"]
            DEV_INSTALL["pip install -e .[develop]"]
            PYTYPE["pytype panda_gym"]
            CODESTYLE["black --check<br/>isort --check"]
            MAKEDOCS["make html"]
            CODECOV["codecov/codecov-action@v4"]
        end
    end
    
    subgraph "External Services"
        GH_ARTIFACTS["GitHub Artifacts"]
        CODECOV_SERVICE["Codecov Service"]
    end
    
    DEV -->|"commits & pushes"| MATRIX
    
    MATRIX --> PYTEST
    PYTEST --> COVERAGE_XML
    
    COVERAGE_XML --> ARTIFACT
    COVERAGE_XML --> DEV_INSTALL
    
    ARTIFACT --> GH_ARTIFACTS
    
    DEV_INSTALL --> PYTYPE
    DEV_INSTALL --> CODESTYLE
    DEV_INSTALL --> MAKEDOCS
    DEV_INSTALL --> CODECOV
    
    CODECOV --> CODECOV_SERVICE
    
    DEV -.->|"optional local run"| LOCAL_TEST
    DEV -.->|"before commit"| LOCAL_FORMAT
    DEV -.->|"optional"| LOCAL_TYPE
    DEV -.->|"test docs"| LOCAL_DOCS
```

The quality assurance pipeline enforces code quality through automated checks. The full test suite runs on all platform/Python combinations, but expensive quality checks (type checking, style checking, documentation building) run only on Ubuntu with Python 3.10 to optimize CI runtime.

**Sources:** [.github/workflows/build.yml:6-81]()

### Code Style Enforcement

Code style is enforced through `black` and `isort` with consistent configuration:

- **Line length:** 127 characters for both tools
- **isort profile:** `black` (ensures compatibility)
- **Checked paths:** `panda_gym` and `test` directories
- **Mode:** `--check` in CI (fail on violations), auto-fix locally

The CI pipeline executes these checks at [.github/workflows/build.yml:60-64]():
```bash
black -l 127 --check panda_gym test
isort -l 127 --profile black --check panda_gym test
```

**Sources:** [.github/workflows/build.yml:59-64]()

### Static Type Checking

Type checking is performed using `pytype`, Google's static analyzer for Python. It runs only on the main package directory (`panda_gym`), not on tests:

- **Execution:** [.github/workflows/build.yml:54-57]()
- **Scope:** `panda_gym/` directory only
- **Platform:** Ubuntu 3.10 only (pytype has platform-specific behavior)

**Sources:** [.github/workflows/build.yml:54-57](), [setup.py:25]()

## Test Suite Architecture

### Diagram: Test Organization and Coverage

```mermaid
graph TB
    subgraph "Test Files"
        ENVS_TEST["test/envs_test.py<br/>Environment Testing"]
        SEED_TEST["test/seed_test.py<br/>Reproducibility Testing"]
        STATE_TEST["test/save_and_restore_test.py<br/>State Management Testing"]
    end
    
    subgraph "Test Functions in envs_test.py"
        RUN_ENV["run_env(env)<br/>Basic environment execution<br/>1000 random steps"]
        TEST_ENV["test_env(env_id)<br/>Parameterized: all 24 ENV_IDS"]
        CHECK_ENV["test_check_env(env_id)<br/>Gymnasium env_checker<br/>Parameterized: all 24 ENV_IDS"]
    end
    
    subgraph "Test Functions in seed_test.py"
        TEST_REACH["test_seed_reach()<br/>seed=12345"]
        TEST_PUSH["test_seed_push()<br/>seed=6789"]
        TEST_SLIDE["test_seed_slide()<br/>seed=13795"]
        TEST_PAP["test_seed_pick_and_place()<br/>seed=794512"]
        TEST_STACK["test_seed_stack()<br/>seed=657894"]
    end
    
    subgraph "Test Functions in state_test.py"
        TEST_SAVE_RESTORE["test_save_and_restore_state()<br/>Verifies observations match"]
        TEST_REMOVE["test_remove_state()<br/>Verifies pybullet.error raised"]
    end
    
    subgraph "Tested Components"
        ALL_ENVS["24 Environment Variants<br/>panda_gym.ENV_IDS"]
        GYM_API["gymnasium.make()<br/>Environment creation"]
        GYM_CHECKER["gymnasium.utils.env_checker<br/>API compliance"]
        SEED_SYSTEM["Random seed system<br/>Reproducibility"]
        STATE_API["save_state()<br/>restore_state()<br/>remove_state()"]
    end
    
    ENVS_TEST --> RUN_ENV
    ENVS_TEST --> TEST_ENV
    ENVS_TEST --> CHECK_ENV
    
    SEED_TEST --> TEST_REACH
    SEED_TEST --> TEST_PUSH
    SEED_TEST --> TEST_SLIDE
    SEED_TEST --> TEST_PAP
    SEED_TEST --> TEST_STACK
    
    STATE_TEST --> TEST_SAVE_RESTORE
    STATE_TEST --> TEST_REMOVE
    
    RUN_ENV -.->|"validates"| ALL_ENVS
    TEST_ENV -.->|"validates"| ALL_ENVS
    CHECK_ENV -.->|"validates"| GYM_CHECKER
    
    TEST_REACH -.->|"validates"| SEED_SYSTEM
    TEST_PUSH -.->|"validates"| SEED_SYSTEM
    TEST_SLIDE -.->|"validates"| SEED_SYSTEM
    TEST_PAP -.->|"validates"| SEED_SYSTEM
    TEST_STACK -.->|"validates"| SEED_SYSTEM
    
    TEST_SAVE_RESTORE -.->|"validates"| STATE_API
    TEST_REMOVE -.->|"validates"| STATE_API
```

The test suite is organized into three main files, each testing a specific aspect of the system:

### Environment Testing (`test/envs_test.py`)

This file contains tests that validate all 24 environment variants work correctly with the gymnasium API:

- **`run_env(env)`** [test/envs_test.py:8-18](): Executes 1000 random steps in an environment, handling episode resets and ensuring the environment can be closed multiple times without error.

- **`test_env(env_id)`** [test/envs_test.py:21-25](): Parameterized test that runs `run_env()` for each environment ID in `panda_gym.ENV_IDS`.

- **`test_check_env(env_id)`** [test/envs_test.py:28-31](): Parameterized test that validates each environment using gymnasium's official `check_env` utility (with render checks skipped).

**Sources:** [test/envs_test.py:1-32]()

### Reproducibility Testing (`test/seed_test.py`)

This file ensures that environment behavior is deterministic when seeded. Each test:
1. Resets the environment with a specific seed twice
2. Executes the same sequence of actions
3. Verifies that final observations match using `np.allclose()`

| Test Function | Environment | Seed | Action Dimension |
|---------------|-------------|------|------------------|
| `test_seed_reach()` | PandaReach-v3 | 12345 | 3 (end-effector) |
| `test_seed_push()` | PandaPush-v3 | 6789 | 3 (end-effector) |
| `test_seed_slide()` | PandaSlide-v3 | 13795 | 3 (end-effector) |
| `test_seed_pick_and_place()` | PandaPickAndPlace-v3 | 794512 | 4 (ee + gripper) |
| `test_seed_stack()` | PandaStack-v3 | 657894 | 4 (ee + gripper) |

Each test verifies that all three observation dictionary keys (`observation`, `achieved_goal`, `desired_goal`) produce identical values across runs with the same seed.

**Sources:** [test/seed_test.py:1-123]()

### State Management Testing (`test/save_and_restore_test.py`)

This file tests the PyBullet state save/restore functionality:

- **`test_save_and_restore_state()`** [test/save_and_restore_test.py:9-27](): Saves a state, executes an action, restores the state, executes the same action again, and verifies observations match.

- **`test_remove_state()`** [test/save_and_restore_test.py:30-36](): Verifies that calling `restore_state()` with a removed state ID raises `pybullet.error`.

**Sources:** [test/save_and_restore_test.py:1-37]()

## Continuous Integration Workflow

### Diagram: CI Pipeline Execution Flow

```mermaid
graph TB
    TRIGGER["Trigger:<br/>pull_request or<br/>workflow_dispatch"]
    
    subgraph "Test Matrix Strategy"
        MATRIX_SETUP["Matrix Configuration:<br/>os: [ubuntu-latest, macos-latest,<br/>macos-13, windows-latest]<br/>python: [3.7, 3.8, 3.9, 3.10]<br/>exclude: macos-latest + 3.7"]
        TOTAL["15 Total Jobs<br/>(16 - 1 excluded)"]
    end
    
    subgraph "Standard Job Steps (All 15 Jobs)"
        CHECKOUT["actions/checkout@v4"]
        SETUP_PY["actions/setup-python@v5<br/>Set up Python $matrix.python-version"]
        INSTALL["pip install --upgrade pip<br/>pip install -e .<br/>pip install pytest-cov"]
        PYTEST["pytest --cov=./ --cov-report=xml"]
    end
    
    subgraph "Conditional Steps (Ubuntu 3.10 Only)"
        SAVE_COV["actions/upload-artifact@v4<br/>name: coverage-report<br/>path: ./coverage.xml"]
        INSTALL_DEV["pip install -e .[develop]"]
        PYTYPE_CHECK["pytype panda_gym"]
        CODESTYLE_CHECK["black -l 127 --check panda_gym test<br/>isort -l 127 --profile black --check"]
        DOCS_BUILD["make html"]
        CODECOV_UPLOAD["codecov/codecov-action@v4<br/>token: CODECOV_TOKEN"]
    end
    
    SUCCESS["All Checks Pass"]
    FAILURE["CI Failure"]
    
    TRIGGER --> MATRIX_SETUP
    MATRIX_SETUP --> TOTAL
    TOTAL --> CHECKOUT
    CHECKOUT --> SETUP_PY
    SETUP_PY --> INSTALL
    INSTALL --> PYTEST
    
    PYTEST -->|"if ubuntu-latest<br/>and python 3.10"| SAVE_COV
    SAVE_COV --> INSTALL_DEV
    INSTALL_DEV --> PYTYPE_CHECK
    INSTALL_DEV --> CODESTYLE_CHECK
    INSTALL_DEV --> DOCS_BUILD
    INSTALL_DEV --> CODECOV_UPLOAD
    
    PYTEST -->|"14 other jobs"| SUCCESS
    PYTYPE_CHECK --> SUCCESS
    CODESTYLE_CHECK --> SUCCESS
    DOCS_BUILD --> SUCCESS
    CODECOV_UPLOAD --> SUCCESS
    
    PYTEST -->|"test failure"| FAILURE
    PYTYPE_CHECK -->|"type error"| FAILURE
    CODESTYLE_CHECK -->|"format violation"| FAILURE
    DOCS_BUILD -->|"doc error"| FAILURE
    CODECOV_UPLOAD -->|"upload failure"| FAILURE
```

The CI workflow is defined in [.github/workflows/build.yml]() and executes on two triggers:
- **`pull_request`**: Automatically runs on all pull requests
- **`workflow_dispatch`**: Manual trigger from GitHub Actions UI

**Sources:** [.github/workflows/build.yml:1-81]()

### Test Matrix Configuration

The test matrix ensures cross-platform compatibility by testing all supported configurations. The matrix is defined at [.github/workflows/build.yml:8-15]():

| Matrix Dimension | Values | Notes |
|------------------|--------|-------|
| Operating Systems | `ubuntu-latest`, `macos-latest`, `macos-13`, `windows-latest` | 4 OS variants |
| Python Versions | `3.7`, `3.8`, `3.9`, `3.10` | 4 Python versions |
| Exclusions | `macos-latest` + `3.7` | ARM64 macOS doesn't support Python 3.7 |
| **Total Jobs** | **15** | (4 × 4) - 1 = 15 |

This matrix strategy provides comprehensive testing coverage while excluding incompatible combinations. The exclusion is necessary because the newer ARM64-based macOS runners (`macos-latest`) cannot run Python 3.7.

**Sources:** [.github/workflows/build.yml:7-15]()

### Conditional Quality Checks

To optimize CI runtime, expensive quality assurance checks run only on a single canonical configuration (Ubuntu with Python 3.10). The conditional is expressed at [.github/workflows/build.yml:41](), [.github/workflows/build.yml:49](), [.github/workflows/build.yml:55](), [.github/workflows/build.yml:61](), [.github/workflows/build.yml:68](), and [.github/workflows/build.yml:74]():

```yaml
if: matrix.os == 'ubuntu-latest' && matrix.python-version == '3.10'
```

This conditional applies to:
1. **Coverage artifact upload** [.github/workflows/build.yml:40-45]()
2. **Development dependencies installation** [.github/workflows/build.yml:48-51]()
3. **Static type checking with pytype** [.github/workflows/build.yml:54-57]()
4. **Code style checking** [.github/workflows/build.yml:60-64]()
5. **Documentation build** [.github/workflows/build.yml:67-70]()
6. **Coverage upload to Codecov** [.github/workflows/build.yml:73-81]()

**Sources:** [.github/workflows/build.yml:38-81]()

### Coverage Reporting

Code coverage is measured using `pytest-cov` and reported to Codecov:

1. **Collection:** All 15 matrix jobs run `pytest --cov=./ --cov-report=xml` [.github/workflows/build.yml:35-36]()
2. **Artifact:** The Ubuntu 3.10 job uploads `coverage.xml` as a GitHub Actions artifact [.github/workflows/build.yml:40-45]()
3. **Upload:** The same job uploads to Codecov using `codecov/codecov-action@v4` with a secret token [.github/workflows/build.yml:73-81]()

The Codecov upload includes several parameters:
- **`files`**: Points to `./coverage.xml`
- **`fail_ci_if_error`**: Set to `true` to fail the build if upload fails
- **`name`**: `codecov-umbrella`
- **`verbose`**: `true` for detailed logging
- **`token`**: `${{ secrets.CODECOV_TOKEN }}` for authentication

**Sources:** [.github/workflows/build.yml:34-81]()

## Version Management

The package version is centrally managed in [panda_gym/version.txt](), which contains a single line with the version number (`3.0.8`). This file is read by:

1. **`setup.py`** [setup.py:5-6](): Reads the version when building the package
2. **`panda_gym/__init__.py`** [panda_gym/__init__.py:5-6](): Exposes the version as `__version__`
3. **`docs/conf.py`** [docs/conf.py:26](): Sets the documentation release version (currently hardcoded as `v3.0.8`)

This centralized approach ensures version consistency across the codebase, though the documentation configuration currently requires manual synchronization.

**Sources:** [panda_gym/version.txt:1](), [setup.py:5-6](), [panda_gym/__init__.py:5-6](), [docs/conf.py:26]()

## Platform Compatibility

The package officially supports:

| Platform | Versions | Validation Method |
|----------|----------|-------------------|
| **Operating Systems** | Ubuntu, macOS (Intel and ARM), Windows | CI test matrix |
| **Python** | 3.7, 3.8, 3.9, 3.10 | CI test matrix + `setup.py` classifiers |
| **Architecture** | x86_64, ARM64 (macOS only) | Implicit through OS support |

Platform support is declared in [setup.py:27-33]() through package classifiers and validated by the CI test matrix. The setup file also includes package metadata at [setup.py:11-22]() that defines the package name, description, author information, and README as the long description.

**Sources:** [setup.py:27-33](), [.github/workflows/build.yml:8-15](), [docs/guide/install.rst:1-27]()

---

