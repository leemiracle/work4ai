<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 9 Development and Testing · fetched 2026-12-07 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_infrastructure.py](tests/test_infrastructure.py)

</details>



## Purpose and Scope

This page provides an overview of the development and testing infrastructure for the PyTorch Soft Actor-Critic implementation. It covers the testing framework setup, available fixtures, development toolchain, and workflows for developers contributing to the codebase.

For detailed information about the test infrastructure components (pytest configuration, fixtures, test discovery), see [Test Infrastructure](#9.1). For information about the development environment setup (Poetry, virtual environments, IDE configuration), see [Development Environment](#9.2).

## Testing Approach

The codebase uses `pytest` as its testing framework, with `pytest-cov` for coverage reporting and `pytest-mock` for mocking capabilities. Tests are organized into three categories using markers:

| Marker | Purpose | Usage |
|--------|---------|-------|
| `@pytest.mark.unit` | Unit tests for individual components | Fast, isolated tests |
| `@pytest.mark.integration` | Integration tests across modules | Tests component interactions |
| `@pytest.mark.slow` | Long-running tests | Expensive computations or training |

**Sources:** [pyproject.toml:44-48]()

## Quick Start for Developers

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov

# Run specific test markers
poetry run pytest -m unit
poetry run pytest -m "not slow"

# Run specific test file
poetry run pytest tests/test_infrastructure.py
```

### Development Setup

```bash
# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Run tests with verbose output
pytest -vv
```

**Sources:** [pyproject.toml:22-24](), [pyproject.toml:28-39]()

## Testing Infrastructure Overview

### Test Organization

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TestsDir["tests/"]
        Conftest["conftest.py<br/>Shared fixtures"]
        TestInfra["test_infrastructure.py<br/>Infrastructure validation"]
    end
    
    subgraph "Source Files"
        Main["main.py"]
        SAC["sac.py"]
        Model["model.py"]
        Memory["replay_memory.py"]
        Utils["utils.py"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>[tool.pytest.ini_options]<br/>[tool.coverage.run]<br/>[tool.coverage.report]"]
    end
    
    TestsDir --> Conftest
    TestsDir --> TestInfra
    
    Conftest -.provides fixtures.-> TestInfra
    
    TestInfra -.validates.-> Main
    TestInfra -.validates.-> SAC
    TestInfra -.validates.-> Model
    TestInfra -.validates.-> Memory
    TestInfra -.validates.-> Utils
    
    PyProject -.configures.-> TestsDir
    PyProject -.configures coverage for.-> Main
    PyProject -.configures coverage for.-> SAC
    PyProject -.configures coverage for.-> Model
    PyProject -.configures coverage for.-> Memory
    PyProject -.configures coverage for.-> Utils
```

**Sources:** [pyproject.toml:26-53](), [tests/conftest.py:1-125](), [tests/test_infrastructure.py:1-130]()

### Pytest Configuration

The `pyproject.toml` file contains comprehensive pytest configuration in the `[tool.pytest.ini_options]` section:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `minversion` | `"8.0"` | Minimum pytest version required |
| `testpaths` | `["tests"]` | Directory containing tests |
| `python_files` | `["test_*.py", "*_test.py"]` | Test file naming patterns |
| `python_classes` | `["Test*"]` | Test class naming pattern |
| `python_functions` | `["test_*"]` | Test function naming pattern |

The configuration includes comprehensive coverage settings with automatic report generation in multiple formats (terminal, HTML, XML).

**Sources:** [pyproject.toml:26-53]()

### Available Fixtures

The `conftest.py` module provides reusable fixtures for all tests:

```mermaid
graph LR
    subgraph "Fixture Categories"
        FileSystem["File System<br/>temp_dir"]
        Environment["Environment<br/>mock_env"]
        Hardware["Hardware<br/>device"]
        Random["Random State<br/>random_seed"]
        Data["Sample Data<br/>sample_state<br/>sample_action<br/>sample_batch"]
        Config["Configuration<br/>mock_config"]
        Logging["Logging<br/>mock_tensorboard_writer"]
        Cleanup["Cleanup<br/>cleanup_torch<br/>capture_stdout"]
    end
    
    FileSystem -.creates temporary directory.-> Tests["Test Functions"]
    Environment -.provides mock Gym env.-> Tests
    Hardware -.provides CPU/GPU device.-> Tests
    Random -.sets numpy/torch seeds.-> Tests
    Data -.generates test tensors.-> Tests
    Config -.provides mock args.-> Tests
    Logging -.mocks TensorBoard.-> Tests
    Cleanup -.cleans up after tests.-> Tests
```

**Key Fixtures:**

| Fixture | Return Type | Purpose |
|---------|------------|---------|
| `temp_dir` | `Path` | Temporary directory, auto-cleaned |
| `mock_env` | `MagicMock` | Gym environment with shape (4,) observation, (2,) action |
| `device` | `torch.device` | CPU device for testing |
| `random_seed` | `int` | Sets seeds to 42 for reproducibility |
| `sample_state` | `torch.Tensor` | Shape (1, 4) state tensor |
| `sample_action` | `torch.Tensor` | Shape (1, 2) action tensor |
| `sample_batch` | `dict` | Batch of 32 experiences with state, action, reward, etc. |
| `mock_config` | `dict` | Configuration dictionary with training parameters |
| `mock_tensorboard_writer` | `MagicMock` | Mocked `SummaryWriter` for TensorBoard |

**Sources:** [tests/conftest.py:16-125]()

## Development Environment Overview

### Dependency Management Architecture

```mermaid
graph TB
    subgraph "Poetry Configuration"
        PyProject["pyproject.toml<br/>[tool.poetry]<br/>[tool.poetry.dependencies]<br/>[tool.poetry.group.dev.dependencies]"]
    end
    
    subgraph "Production Dependencies"
        Python["python ^3.8"]
        Gym["gym ^0.26.2"]
        NumPy["numpy ^1.24.0"]
        Torch["torch ^2.0.0"]
        TB["tensorboard ^2.13.0"]
    end
    
    subgraph "Development Dependencies"
        Pytest["pytest ^8.0.0"]
        PytestCov["pytest-cov ^5.0.0"]
        PytestMock["pytest-mock ^3.14.0"]
    end
    
    subgraph "Virtual Environment"
        VEnv["venv/ or .venv/<br/>Isolated Python environment"]
    end
    
    PyProject -->|specifies| Python
    PyProject -->|specifies| Gym
    PyProject -->|specifies| NumPy
    PyProject -->|specifies| Torch
    PyProject -->|specifies| TB
    PyProject -->|specifies dev| Pytest
    PyProject -->|specifies dev| PytestCov
    PyProject -->|specifies dev| PytestMock
    
    Python -.installed in.-> VEnv
    Gym -.installed in.-> VEnv
    NumPy -.installed in.-> VEnv
    Torch -.installed in.-> VEnv
    TB -.installed in.-> VEnv
    Pytest -.installed in.-> VEnv
    PytestCov -.installed in.-> VEnv
    PytestMock -.installed in.-> VEnv
```

**Sources:** [pyproject.toml:1-21]()

### Git Ignore Patterns

The `.gitignore` file excludes development artifacts from version control:

| Category | Patterns | Purpose |
|----------|----------|---------|
| **Compiled Python** | `__pycache__/`, `*.py[cod]`, `*$py.class` | Bytecode files |
| **Testing** | `.pytest_cache/`, `.coverage`, `htmlcov/`, `coverage.xml` | Test artifacts |
| **Virtual Environments** | `venv/`, `env/`, `.venv/`, `virtualenv/` | Python environments |
| **Distribution** | `build/`, `dist/`, `*.egg-info/`, `wheels/` | Build artifacts |
| **IDE** | `.vscode/`, `.idea`, `*.swp`, `.DS_Store` | Editor files |
| **Training** | `runs/` | TensorBoard logs |
| **Poetry** | `poetry.toml` | Local Poetry config |

**Sources:** [.gitignore:1-65]()

## Coverage Configuration

### Coverage Scope

The `[tool.coverage.run]` section in `pyproject.toml` defines what code is measured:

```mermaid
graph TB
    subgraph "Coverage Source"
        Root["source = ['.']<br/>Measure all Python files in root"]
    end
    
    subgraph "Excluded from Coverage"
        Tests["*/tests/*"]
        TestFiles["*/test_*"]
        Cache["*/__pycache__/*"]
        VEnv["*/venv/*<br/>*/virtualenv/*<br/>*/.venv/*"]
        Build["*/dist/*<br/>*/build/*<br/>*.egg-info/*"]
        Setup["setup.py<br/>conftest.py"]
    end
    
    Root -.excludes.-> Tests
    Root -.excludes.-> TestFiles
    Root -.excludes.-> Cache
    Root -.excludes.-> VEnv
    Root -.excludes.-> Build
    Root -.excludes.-> Setup
```

**Sources:** [pyproject.toml:55-69]()

### Coverage Reports

Coverage reports are generated in multiple formats:

| Format | Output Location | Purpose |
|--------|-----------------|---------|
| Terminal | `stdout` | Immediate feedback with missing lines |
| HTML | `htmlcov/` directory | Interactive browsing of coverage |
| XML | `coverage.xml` | CI/CD integration |

The configuration uses `--cov-fail-under=0`, meaning tests won't fail due to low coverage (permissive for development).

**Sources:** [pyproject.toml:28-39](), [pyproject.toml:90-94]()

## Test Validation Suite

### Infrastructure Validation Tests

The `test_infrastructure.py` file contains tests that validate the testing infrastructure itself:

```mermaid
graph TB
    subgraph "TestInfrastructureSetup"
        PythonPath["test_python_path_configured<br/>Validates sys.path includes root"]
        Imports["test_project_imports_work<br/>Validates all modules importable"]
        Fixtures["test_fixtures_available<br/>Validates conftest fixtures"]
        TempDir["test_temp_dir_cleanup<br/>Validates temp_dir fixture"]
        MockEnv["test_mock_env_fixture<br/>Validates mock_env fixture"]
        Tensors["test_sample_tensors<br/>Validates sample_state/action/batch"]
        Config["test_mock_config<br/>Validates mock_config fixture"]
        Markers["test_unit_marker<br/>test_integration_marker<br/>test_slow_marker"]
        Coverage["test_coverage_source_files_exist<br/>Validates source files exist"]
    end
    
    subgraph "TestPytestConfiguration"
        ConfigExists["test_pytest_config_exists<br/>Validates pyproject.toml sections"]
        Discovery["test_test_discovery_patterns<br/>Validates test patterns"]
    end
    
    PythonPath -.validates.-> SysPath["sys.path configuration"]
    Imports -.validates.-> Modules["model, sac, replay_memory, utils"]
    Fixtures -.validates.-> FixtureSystem["conftest.py fixtures"]
    TempDir -.validates.-> TempDirFixture["temp_dir fixture"]
    MockEnv -.validates.-> MockEnvFixture["mock_env fixture"]
    Tensors -.validates.-> SampleFixtures["sample_* fixtures"]
    Config -.validates.-> MockConfigFixture["mock_config fixture"]
    Markers -.validates.-> PytestMarkers["unit/integration/slow markers"]
    Coverage -.validates.-> SourceFiles["Source .py files"]
    ConfigExists -.validates.-> PyprojectToml["pyproject.toml"]
    Discovery -.validates.-> DiscoveryPatterns["python_files/classes/functions"]
```

**Key Test Classes:**

- `TestInfrastructureSetup`: Validates fixtures, imports, and test environment setup [tests/test_infrastructure.py:13-104]()
- `TestPytestConfiguration`: Validates pytest and coverage configuration [tests/test_infrastructure.py:106-127]()

**Sources:** [tests/test_infrastructure.py:1-130]()

## Development Workflow

### Typical Development Cycle

```mermaid
graph TD
    Start["Start Development"] --> Clone["Clone Repository"]
    Clone --> InstallPoetry["poetry install<br/>Install dependencies"]
    InstallPoetry --> ActivateEnv["poetry shell<br/>Activate virtual environment"]
    
    ActivateEnv --> Develop["Modify source files"]
    Develop --> WriteTests["Write/update tests"]
    WriteTests --> RunTests["pytest -vv<br/>Run tests"]
    
    RunTests --> TestsPass{Tests Pass?}
    TestsPass -->|No| Debug["Debug failures"]
    Debug --> Develop
    
    TestsPass -->|Yes| CheckCoverage["pytest --cov<br/>Check coverage"]
    CheckCoverage --> ReviewCoverage["Review htmlcov/index.html"]
    ReviewCoverage --> CoverageOK{Coverage OK?}
    
    CoverageOK -->|No| AddTests["Add more tests"]
    AddTests --> RunTests
    
    CoverageOK -->|Yes| Commit["git commit"]
    Commit --> Push["git push"]
    
    Push --> Done["Done"]
```

**Sources:** [pyproject.toml:10-20](), [pyproject.toml:26-53]()

## Key Testing Patterns

### Fixture Usage Pattern

Tests use fixtures by declaring them as function parameters:

```python
def test_example(temp_dir, mock_env, device, random_seed):
    # temp_dir is a Path to temporary directory
    # mock_env is a MagicMock Gym environment
    # device is torch.device("cpu")
    # random_seed is 42 (already set)
    pass
```

**Sources:** [tests/conftest.py:16-125](), [tests/test_infrastructure.py:32-39]()

### Test Organization Pattern

Tests are organized by class with descriptive names:

```python
class TestComponentName:
    """Test suite for ComponentName."""
    
    def test_specific_behavior(self):
        """Test that specific behavior works."""
        # Test implementation
        pass
```

**Sources:** [tests/test_infrastructure.py:13-14](), [tests/test_infrastructure.py:106-107]()

### Mock Environment Pattern

The `mock_env` fixture provides a standardized mock for Gym environments:

- `observation_space.shape = (4,)` - State dimension
- `action_space.shape = (2,)` - Action dimension  
- `reset()` returns `np.zeros(4)` - Initial state
- `step(action)` returns `(np.zeros(4), 0.0, False, {})` - Transition

**Sources:** [tests/conftest.py:24-34](), [tests/test_infrastructure.py:47-57]()

## Summary

The development and testing infrastructure provides:

1. **Automated Testing**: pytest with comprehensive configuration in `pyproject.toml`
2. **Reusable Fixtures**: Shared test utilities in `conftest.py` for environment, data, and configuration mocks
3. **Coverage Reporting**: Multi-format coverage reports (terminal, HTML, XML) with configurable exclusions
4. **Test Markers**: Organization by unit/integration/slow markers for selective test execution
5. **Dependency Management**: Poetry-based dependency management with separate dev dependencies
6. **Clean Development Environment**: Comprehensive `.gitignore` to exclude artifacts and IDE files

For detailed information about test infrastructure components, see [Test Infrastructure](#9.1). For development environment setup details, see [Development Environment](#9.2).

---

