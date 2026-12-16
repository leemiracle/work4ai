<!-- source: DeepWiki mcp.deepwiki.com · repo bayesianbandits/bayesianbandits · page 7 Development and Testing · fetched 2026-12-07 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.python-version](.python-version)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_exp3a.py](tests/test_exp3a.py)
- [uv.lock](uv.lock)

</details>



This document covers the development workflow, testing infrastructure, and build system for the bayesianbandits library. It provides information for contributors who want to understand how to set up a development environment, run tests, and contribute to the project.

For information about the actual testing of individual components and algorithms, see the examples in [Examples and Tutorials](#6). For details about the package structure and organization, see [Package Structure](#1.2).

## Development Environment Setup

The bayesianbandits project uses `uv` as its primary package manager and build tool. The development environment requires Python 3.10 or higher, as specified in [.python-version:1]().

### Required System Dependencies

The project requires several system-level dependencies for scientific computing and sparse matrix operations:

```bash
sudo apt-get install -y swig libsuitesparse-dev
```

These dependencies support the optional `scikit-sparse` package for CHOLMOD sparse matrix operations, which enhances performance for high-dimensional contextual bandits.

**Sources:** [.github/workflows/ci.yml:30-31](), [.github/workflows/build.yml:25-27]()

### Development Dependencies

The project defines comprehensive development dependencies in the `uv.lock` file, including:

| Category | Tools | Purpose |
|----------|--------|---------|
| Testing | `pytest`, `pytest-cov`, `coverage` | Unit testing and coverage reporting |
| Code Quality | `black`, `flake8`, `pyright` | Formatting, linting, and type checking |
| Documentation | `sphinx`, `sphinx-rtd-theme`, `nbsphinx`, `numpydoc` | Documentation generation |
| Development | `ipython`, `ipykernel`, `jupyter`, `matplotlib`, `pandas` | Interactive development |
| Profiling | `line-profiler` | Performance analysis |
| Optimization | `optuna` | Hyperparameter tuning |

**Sources:** [uv.lock:84-102](), [uv.lock:115-133]()

## Testing Infrastructure

### Test Organization

The test suite follows a modular structure that mirrors the package organization:

```mermaid
graph TB
    subgraph "Test Suite Structure"
        TestAPI["test_api.py<br/>Core API Testing"]
        TestEXP3A["test_exp3a.py<br/>EXP3A Algorithm Testing"]
        TestOther["Other test files<br/>Component-specific tests"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>Individual component testing"]
        IntegrationTests["Integration Tests<br/>Agent workflow testing"]
        PropertyTests["Property Tests<br/>Algorithm behavior validation"]
    end
    
    subgraph "Test Fixtures"
        LearnerFixture["learner_class fixture<br/>Parameterized learner testing"]
        PolicyFixture["choice fixture<br/>Policy testing"]
        BanditFixture["bandit_instance fixture<br/>Agent testing"]
    end
    
    TestAPI --> UnitTests
    TestEXP3A --> PropertyTests
    TestAPI --> IntegrationTests
    
    LearnerFixture --> TestAPI
    PolicyFixture --> TestAPI
    BanditFixture --> TestAPI
```

**Sources:** [tests/test_api.py:1-468](), [tests/test_exp3a.py:1-712]()

### Core API Testing

The `TestBandits` class in `test_api.py` provides comprehensive testing of the core agent functionality:

```mermaid
graph LR
    subgraph "TestBandits Methods"
        TestPull["test_pull()<br/>Basic arm selection"]
        TestBatchPull["test_batch_pull()<br/>Multiple context handling"]
        TestUpdate["test_update()<br/>Learning from rewards"]
        TestDecay["test_decay()<br/>Forgetting mechanism"]
        TestArmOps["test_add_arm()<br/>test_remove_arm()<br/>Dynamic arm management"]
    end
    
    subgraph "Agent Types Tested"
        Agent["Agent<br/>Non-contextual bandits"]
        ContextualAgent["ContextualAgent<br/>Context-dependent decisions"]
    end
    
    subgraph "Learner Types Tested"
        DirichletClassifier["DirichletClassifier<br/>Classification tasks"]
        GammaRegressor["GammaRegressor<br/>Positive rewards"]
        NormalRegressor["NormalRegressor<br/>Continuous rewards"]
        NormalInverseGamma["NormalInverseGammaRegressor<br/>Bayesian linear regression"]
    end
    
    TestPull --> Agent
    TestPull --> ContextualAgent
    TestBatchPull --> ContextualAgent
    TestUpdate --> Agent
    TestUpdate --> ContextualAgent
    
    Agent --> DirichletClassifier
    Agent --> GammaRegressor
    ContextualAgent --> NormalRegressor
    ContextualAgent --> NormalInverseGamma
```

**Sources:** [tests/test_api.py:107-197](), [tests/test_api.py:28-51]()

### Specialized Algorithm Testing

The `test_exp3a.py` file demonstrates comprehensive testing of the EXP3A algorithm across multiple dimensions:

```mermaid
graph TB
    subgraph "EXP3A Test Classes"
        TestBasics["TestEXP3ABasics<br/>Initialization & parameters"]
        TestSelection["TestEXP3AArmSelection<br/>Selection mechanics"]
        TestUpdates["TestEXP3AUpdates<br/>Learning & importance weighting"]
        TestEdgeCases["TestEXP3AEdgeCases<br/>Boundary conditions"]
        TestProperties["TestEXP3AProperties<br/>Theoretical guarantees"]
    end
    
    subgraph "Testing Approaches"
        MockArms["Mock Arms<br/>Controlled reward simulation"]
        RealArms["Real Arms<br/>Actual learner integration"]
        AdversarialTests["Adversarial Testing<br/>Robustness validation"]
        StatisticalTests["Statistical Testing<br/>Convergence properties"]
    end
    
    TestBasics --> MockArms
    TestSelection --> RealArms
    TestUpdates --> RealArms
    TestEdgeCases --> MockArms
    TestProperties --> AdversarialTests
    TestProperties --> StatisticalTests
```

**Sources:** [tests/test_exp3a.py:21-58](), [tests/test_exp3a.py:60-170](), [tests/test_exp3a.py:417-552]()

### Test Fixtures and Parameterization

The test suite uses pytest fixtures to enable comprehensive parameterized testing:

```python
@pytest.fixture(params=[
    DirichletClassifier({1: 1.0, 2: 1.0}),
    GammaRegressor(alpha=1, beta=1),
    NormalRegressor(alpha=1, beta=1),
    NormalRegressor(alpha=1, beta=1, sparse=True),
    NormalInverseGammaRegressor(),
    NormalInverseGammaRegressor(sparse=True),
])
def learner_class(request):
    return request.param
```

This approach ensures that all core functionality is tested across different learner types and configurations, including sparse matrix support.

**Sources:** [tests/test_api.py:28-51](), [tests/test_api.py:54-67]()

## Continuous Integration Pipeline

### CI Workflow

The main CI workflow triggers on pushes to master and pull requests:

```mermaid
graph LR
    subgraph "CI Pipeline Steps"
        Checkout["actions/checkout@v4<br/>Get source code"]
        SetupUV["astral-sh/setup-uv@v5<br/>Install uv package manager"]
        SetupPython["actions/setup-python@v5<br/>Setup Python environment"]
        InstallDeps["Install Dependencies<br/>System + Python packages"]
        RunTests["uv run pytest<br/>Execute test suite"]
        UploadCov["codecov/codecov-action@v3<br/>Upload coverage"]
    end
    
    Checkout --> SetupUV
    SetupUV --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunTests
    RunTests --> UploadCov
```

The CI pipeline runs on `ubuntu-latest` and includes comprehensive dependency installation and test execution with coverage reporting.

**Sources:** [.github/workflows/ci.yml:14-39]()

### Build and Release Pipeline

The build workflow handles package building and publishing to PyPI:

```mermaid
graph LR
    subgraph "Build Pipeline"
        TriggerRelease["Release Published<br/>GitHub release trigger"]
        SetupEnv["Environment Setup<br/>uv + Python + dependencies"]
        RunTests["Test Execution<br/>Full test suite"]
        Build["uv build<br/>Create distribution packages"]
        Publish["uv publish<br/>Upload to PyPI"]
    end
    
    TriggerRelease --> SetupEnv
    SetupEnv --> RunTests
    RunTests --> Build
    Build --> Publish
```

The build pipeline ensures that all releases are tested before publication and uses secure token-based authentication for PyPI uploads.

**Sources:** [.github/workflows/build.yml:4-37]()

## Development Tools and Workflow

### Code Quality Tools

The project enforces code quality through multiple tools:

- **black**: Code formatting with consistent style
- **flake8**: Linting for code quality issues  
- **pyright**: Static type checking for type safety

These tools are configured as development dependencies and can be run locally during development.

**Sources:** [uv.lock:116](), [uv.lock:118](), [uv.lock:128]()

### Testing Commands

The standard testing workflow uses pytest with coverage reporting:

```bash
# Run full test suite with coverage
uv run pytest --cov=./ --cov-report=xml

# Run specific test file
uv run pytest tests/test_api.py

# Run with verbose output
uv run pytest -v
```

The `--cov-report=xml` flag generates coverage reports compatible with external services like Codecov.

**Sources:** [.github/workflows/ci.yml:34]()

### Development Dependencies Setup

To set up a complete development environment:

1. Install system dependencies for sparse matrix support
2. Use `uv sync` to install all development dependencies
3. Run tests to verify the setup

```bash
# Install system dependencies
sudo apt-get install -y swig libsuitesparse-dev

# Install Python dependencies
uv sync

# Verify installation
uv run pytest
```

**Sources:** [.github/workflows/ci.yml:29-31]()

## Test Coverage and Quality Metrics

### Coverage Integration

The project integrates with Codecov for coverage tracking and reporting. Coverage reports are generated during CI runs and uploaded automatically, providing visibility into test coverage across the codebase.

The coverage configuration targets the entire project (`--cov=./`) and generates XML reports for integration with external services.

**Sources:** [.github/workflows/ci.yml:34](), [.github/workflows/ci.yml:36-39]()

### Testing Best Practices

The test suite demonstrates several best practices:

1. **Parameterized Testing**: Using fixtures to test multiple configurations
2. **Property-Based Testing**: Validating algorithm properties like sublinear regret
3. **Edge Case Testing**: Handling boundary conditions and extreme parameters
4. **Integration Testing**: Testing complete agent workflows
5. **Mock Testing**: Using controlled environments for predictable testing

**Sources:** [tests/test_api.py:28-51](), [tests/test_exp3a.py:420-472](), [tests/test_exp3a.py:287-342]()

---

