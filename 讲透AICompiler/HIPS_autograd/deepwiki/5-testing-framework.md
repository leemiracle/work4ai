<!-- source: DeepWiki mcp.deepwiki.com · repo HIPS/autograd · page 5 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/numpy_utils.py](tests/numpy_utils.py)
- [tests/test_systematic.py](tests/test_systematic.py)

</details>



## Purpose and Scope

This document describes the testing framework used in the Autograd codebase. Autograd employs a comprehensive testing strategy to ensure the accuracy of automatic differentiation across a wide variety of NumPy and SciPy functions. The testing framework verifies both forward-mode (Jacobian-vector products) and reverse-mode (vector-Jacobian products) differentiation with a focus on numerical accuracy.

For details about specific components within the testing framework, see the following sub-pages:
- [Systematic Testing](#5.1)
- [Gradient Verification](#5.2)
- [SciPy Testing](#5.3)

Sources: [tests/test_systematic.py:1-631](), [.github/workflows/test.yml:1-80](), [noxfile.py:1-60]()

## Testing Architecture Overview

The Autograd testing framework uses a layered approach to verify the correctness of gradients computed by automatic differentiation.

```mermaid
graph TD
    subgraph "Test Execution Framework"
        NoxSession["nox sessions"]
        PyTest["pytest"]
        CI["GitHub Actions"]
    end

    subgraph "Test Utilities"
        ComboCheck["combo_check()"]
        CheckGrads["check_grads()"]
        StatCheck["stat_check()"]
        UfuncChecks["unary_ufunc_check()/binary_ufunc_check()"]
    end

    subgraph "Test Types"
        Systematic["Systematic Tests"]
        GradientTests["Gradient Verification Tests"]
        SciPyTests["SciPy Tests"]
        NumpyTests["NumPy Tests"]
    end

    CI --> NoxSession
    NoxSession --> PyTest
    PyTest --> Systematic
    PyTest --> GradientTests
    PyTest --> SciPyTests
    PyTest --> NumpyTests
    
    Systematic --> ComboCheck
    GradientTests --> CheckGrads
    SciPyTests --> ComboCheck
    NumpyTests --> StatCheck
    NumpyTests --> UfuncChecks
    
    ComboCheck --> CheckGrads
    StatCheck --> ComboCheck
    UfuncChecks --> ComboCheck
```

Sources: [tests/test_systematic.py:1-15](), [.github/workflows/test.yml:23-51](), [noxfile.py:28-37]()

## Core Testing Components

### Systematic Testing Approach

Autograd uses a systematic combinatorial testing approach to thoroughly test the differentiation of NumPy functions across a wide range of inputs and configurations.

```mermaid
graph TD
    TestFunction["Test Function (e.g., test_sin)"] --> CheckFunction["Helper Check Function\n(e.g., unary_ufunc_check)"]
    CheckFunction --> ComboCheck["combo_check(function, argnum)"]
    ComboCheck --> InputCombinations["Generate Input Combinations"]
    InputCombinations --> CheckGrads["Check Gradients"]
    CheckGrads --> CompareResults["Compare Autograd vs Numerical Gradients"]
    
    subgraph "Input Types Tested"
        Scalars["Scalars"]
        Vectors["Vectors"]
        Matrices["Matrices"]
        ComplexNumbers["Complex Numbers"]
    end
    
    InputCombinations --> Scalars
    InputCombinations --> Vectors
    InputCombinations --> Matrices
    InputCombinations --> ComplexNumbers
```

The framework systematically tests:
1. **Array statistics functions** (sum, mean, min, max, etc.)
2. **Unary universal functions** (sin, cos, exp, log, etc.)
3. **Binary universal functions** (add, multiply, divide, etc.)
4. **Miscellaneous operations** (transpose, dot, matmul, etc.)

Sources: [tests/test_systematic.py:13-45](), [tests/test_systematic.py:48-184](), [tests/test_systematic.py:187-239]()

### Test Utility Functions

The testing framework provides several utility functions to simplify testing of different types of operations:

| Utility Function | Purpose | Source |
|-----------------|---------|--------|
| `combo_check` | Generates combinations of inputs and tests a function on each | [autograd/test_util.py]() |
| `stat_check` | Tests statistical functions (sum, mean, etc.) | [tests/numpy_utils.py:5-21]() |
| `unary_ufunc_check` | Tests unary operations (sin, exp, log, etc.) | [tests/numpy_utils.py:23-33]() |
| `binary_ufunc_check` | Tests binary operations (add, multiply, etc.) | [tests/numpy_utils.py:36-51]() |
| `binary_ufunc_check_no_same_args` | Tests binary operations where arguments must differ | [tests/numpy_utils.py:54-78]() |

These utility functions systematically generate test cases with different input shapes, data types, and parameters to thoroughly test each operation.

Sources: [tests/numpy_utils.py:1-82]()

### Testing Input Patterns

The testing framework uses helper functions to generate diverse input patterns for testing different NumPy functions:

```mermaid
flowchart LR
    subgraph "Input Generators"
        R["R() - Real Arrays"]
        C["C() - Complex Arrays"]
    end

    subgraph "Function Types"
        StatFuncs["Statistical Functions"]
        UnaryUfuncs["Unary Universal Functions"]
        BinaryUfuncs["Binary Universal Functions"]
        MiscOps["Miscellaneous Operations"]
    end

    subgraph "Test Patterns"
        Scalar["Scalar Values"]
        Vector["1D Arrays"]
        Matrix["2D Arrays"]
        Tensor["ND Arrays"]
        AxisParams["Axis Parameters"]
        KeepdimsParams["keepdims Parameters"]
        ShapeBroadcasting["Shape Broadcasting"]
    end

    R --> Scalar
    R --> Vector
    R --> Matrix
    R --> Tensor
    C --> Scalar
    C --> Vector
    C --> Matrix
    C --> Tensor

    Scalar --> StatFuncs
    Vector --> StatFuncs
    Matrix --> StatFuncs
    Tensor --> StatFuncs
    AxisParams --> StatFuncs
    KeepdimsParams --> StatFuncs

    Scalar --> UnaryUfuncs
    Vector --> UnaryUfuncs
    Matrix --> UnaryUfuncs
    Tensor --> UnaryUfuncs

    Scalar --> BinaryUfuncs
    Vector --> BinaryUfuncs
    Matrix --> BinaryUfuncs
    Tensor --> BinaryUfuncs
    ShapeBroadcasting --> BinaryUfuncs

    Vector --> MiscOps
    Matrix --> MiscOps
    Tensor --> MiscOps
```

Sources: [tests/test_systematic.py:244-245](), [tests/test_systematic.py:248-631]()

## Testing Infrastructure

### Continuous Integration

Autograd uses GitHub Actions for automated testing across multiple platforms and Python versions:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        TriggerEvents["Triggers:\n- Pull Requests\n- Push to master\n- Daily Schedule\n- Manual"]
        
        subgraph "Regular Tests Job"
            RegularTests["Regular Tests"]
            RegularMatrix["Test Matrix:\n- Platforms: Ubuntu, macOS, Windows\n- Python: 3.9-3.13, PyPy"]
            RegTestCmd["Command: uvx nox -s tests"]
        end
        
        subgraph "Nightly Tests Job"
            NightlyTests["Nightly Tests"]
            NightlyMatrix["Test Matrix:\n- Platforms: Ubuntu, macOS, Windows\n- Python: 3.x"]
            NightlyTestCmd["Command: uvx nox -s nightly-tests"]
        end
    end
    
    TriggerEvents --> RegularTests
    TriggerEvents --> NightlyTests
    RegularTests --> RegularMatrix
    RegularMatrix --> RegTestCmd
    NightlyTests --> NightlyMatrix
    NightlyMatrix --> NightlyTestCmd
```

The CI system runs tests on:
- Multiple platforms (Ubuntu, macOS, Windows, including ARM architecture)
- Multiple Python versions (3.9, 3.10, 3.11, 3.12, 3.13, PyPy 3.9, PyPy 3.10)
- Both regular dependency versions and nightly builds of NumPy and SciPy

Sources: [.github/workflows/test.yml:1-80]()

### Nox Sessions

Autograd uses Nox to manage test environments and run test sessions locally and in CI:

| Nox Session | Purpose | Command |
|-------------|---------|---------|
| tests | Run regular tests with installed dependencies | `nox -s tests` |
| nightly-tests | Run tests against nightly builds of NumPy and SciPy | `nox -s nightly-tests` |
| lint | Run linting checks | `nox -s lint` |
| validate-package | Validate package distribution | `nox -s validate-package` |

The test sessions handle differences between regular Python and PyPy implementations, installing appropriate dependencies for each.

Sources: [noxfile.py:17-59](), [CONTRIBUTING.md:1-35]()

### Test Configuration

Autograd uses pytest with specific configurations to run tests effectively:

```mermaid
flowchart LR
    subgraph "pytest Configuration"
        PytestConfig["pytest.ini_options in pyproject.toml"]
        CoverageConfig["coverage Configuration"]
        Fixtures["Fixtures in conftest.py"]
    end
    
    subgraph "Key Features"
        Parallelism["Parallel Testing (pytest-xdist)"]
        Coverage["Coverage Reporting"]
        FixedSeed["Fixed Random Seed"]
    end
    
    PytestConfig --> Parallelism
    PytestConfig --> Coverage
    CoverageConfig --> Coverage
    Fixtures --> FixedSeed
```

Key pytest configuration includes:
- Parallel test execution with pytest-xdist
- Coverage reporting with pytest-cov
- Fixed random seed for reproducible tests

Sources: [pyproject.toml:64-74](), [tests/conftest.py:1-8]()

## Running Tests Locally

To run Autograd tests locally, developers can use the following approaches:

1. **Using Nox (recommended)**:
   ```
   # Install Nox
   pip install nox
   
   # Run all tests
   nox -s tests
   
   # Run specific test files
   nox -s tests -- tests/test_systematic.py
   ```

2. **Using pytest directly** (after installing dependencies):
   ```
   pytest tests/
   ```

3. **Running against nightly dependencies**:
   ```
   nox -s nightly-tests
   ```

Sources: [CONTRIBUTING.md:1-35](), [noxfile.py:28-59]()

## Summary

The Autograd testing framework provides comprehensive verification of the library's automatic differentiation capabilities using:

1. **Systematic testing** that covers a wide range of NumPy and SciPy functions
2. **Gradient verification** that compares Autograd's gradients with numerical approximations
3. **Diverse input patterns** from scalars to multi-dimensional arrays, including complex numbers
4. **CI/CD infrastructure** that tests across multiple platforms and Python versions
5. **Testing utilities** that simplify testing of different types of operations

This testing architecture ensures that Autograd can reliably compute derivatives for a wide range of mathematical operations used in scientific computing, machine learning, and optimization.

---

