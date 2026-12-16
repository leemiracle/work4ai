<!-- source: DeepWiki mcp.deepwiki.com · repo erocarrera/pefile · page 4 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [tests/pefile_test.py](tests/pefile_test.py)
- [tox.ini](tox.ini)

</details>



This document provides an overview of the development and testing infrastructure for the pefile library. It covers the testing framework, continuous integration pipeline, and development workflows used to maintain code quality and ensure reliable functionality across multiple Python versions and operating systems.

For detailed information about specific testing components, see [Testing Framework](#4.1). For CI/CD pipeline details, see [CI/CD Pipeline and Automation](#4.2). For development environment setup instructions, see [Development Environment Setup](#4.3).

## Testing Architecture Overview

The pefile library employs a comprehensive testing strategy that combines unit testing, regression testing, and continuous integration to ensure code quality and compatibility across different environments.

```mermaid
graph TB
    subgraph "Test Execution Environment"
        TOX["tox.ini<br/>Test Environment Manager"]
        PYTEST["pytest<br/>Test Runner"]
        COVERAGE["coverage<br/>Code Coverage Tool"]
    end
    
    subgraph "Test Suites"
        MAIN_TESTS["tests/pefile_test.py<br/>Test_pefile class"]
        EXPORT_TESTS["tests/export_test.py<br/>Export functionality tests"]
        TEST_DATA["tests/test_files/<br/>Regression test data"]
        CONTROL_DATA["*.dmp files<br/>Expected output control data"]
    end
    
    subgraph "CI Pipeline"
        GH_WORKFLOW[".github/workflows/tests.yaml<br/>GitHub Actions workflow"]
        TEST_MATRIX["Python 3.8-3.12 × OS Matrix<br/>ubuntu/macos/windows"]
        EXTERNAL_TESTS["pefile-tests repository<br/>Additional test data"]
    end
    
    subgraph "Code Quality"
        FLAKE8["flake8<br/>Style and syntax checking"]
        SECURITY["Security hardening<br/>step-security/harden-runner"]
    end
    
    TOX --> PYTEST
    PYTEST --> MAIN_TESTS
    PYTEST --> EXPORT_TESTS
    MAIN_TESTS --> TEST_DATA
    MAIN_TESTS --> CONTROL_DATA
    PYTEST --> COVERAGE
    
    GH_WORKFLOW --> TEST_MATRIX
    GH_WORKFLOW --> TOX
    GH_WORKFLOW --> FLAKE8
    GH_WORKFLOW --> EXTERNAL_TESTS
    GH_WORKFLOW --> SECURITY
```

Sources: [.github/workflows/tests.yaml:1-115](), [tests/pefile_test.py:1-661](), [tox.ini:1-24]()

## Test Execution Workflow

The testing workflow integrates multiple tools and processes to ensure comprehensive validation of the pefile library functionality.

```mermaid
flowchart TD
    PUSH["git push trigger"]
    
    subgraph "GitHub Actions Workflow"
        CHECKOUT["actions/checkout"]
        PYTHON_SETUP["actions/setup-python"]
        DEPS["Install dependencies<br/>pip install flake8 tox tox-gh-actions"]
        LINT["flake8 syntax checking"]
        CLONE_TESTS["Clone pefile-tests repository"]
        TOX_RUN["python -m tox execution"]
    end
    
    subgraph "Tox Environment"
        ENV_MATRIX["Python environments<br/>py38, py39, py310, py311, py312"]
        PYTEST_EXEC["pytest test execution"]
        COV_RUN["coverage run -p -m pytest"]
    end
    
    subgraph "Test Suite Execution"
        REGRESSION["test_pe_image_regression_test()<br/>Regression validation"]
        IMPHASH["test_imphash()<br/>Import hash validation"]
        EXPHASH["test_exphash()<br/>Export hash validation"]
        CHECKSUM["test_checksum()<br/>PE checksum validation"]
        EDGE_CASES["Error condition tests<br/>Empty files, corrupted data"]
    end
    
    subgraph "Coverage Analysis"
        COV_COMBINE["coverage combine"]
        COV_REPORT["coverage report -m"]
        COV_JSON["coverage json"]
        BADGE["Dynamic coverage badge"]
    end
    
    PUSH --> CHECKOUT
    CHECKOUT --> PYTHON_SETUP
    PYTHON_SETUP --> DEPS
    DEPS --> LINT
    LINT --> CLONE_TESTS
    CLONE_TESTS --> TOX_RUN
    
    TOX_RUN --> ENV_MATRIX
    ENV_MATRIX --> PYTEST_EXEC
    PYTEST_EXEC --> COV_RUN
    
    COV_RUN --> REGRESSION
    COV_RUN --> IMPHASH
    COV_RUN --> EXPHASH
    COV_RUN --> CHECKSUM
    COV_RUN --> EDGE_CASES
    
    COV_RUN --> COV_COMBINE
    COV_COMBINE --> COV_REPORT
    COV_REPORT --> COV_JSON
    COV_JSON --> BADGE
```

Sources: [.github/workflows/tests.yaml:29-115](), [tox.ini:4-16]()

## Core Testing Components

### Test_pefile Class Structure

The main test suite is implemented in the `Test_pefile` class, which provides comprehensive regression testing and functionality validation.

| Test Method | Purpose | Test Files Used |
|-------------|---------|-----------------|
| `test_pe_image_regression_test()` | Validates PE parsing output against control data | All files in `tests/test_files/` |
| `test_get_rich_header_hash()` | Verifies RICH header hash calculations | `kernel32.dll` |
| `test_selective_loading_integrity()` | Tests fast_load vs full parsing consistency | `MSVBVM60.DLL` |
| `test_imphash()` | Validates import hash generation | `mfc40.dll`, `kernel32.dll`, others |
| `test_exphash()` | Validates export hash generation | Same as imphash tests |
| `test_write_header_fields()` | Tests PE modification capabilities | `MSVBVM60.DLL` |
| `test_checksum()` | Verifies PE checksum calculation | Various checksum test files |

Sources: [tests/pefile_test.py:12-661]()

### Regression Testing Methodology

The regression testing system uses a control file approach to ensure consistent output across different versions:

1. **Test File Loading**: `_load_test_files()` scans `tests/test_files/` directory for PE files [tests/pefile_test.py:18-27]()
2. **Output Generation**: Each PE file is processed using `pe.dump_info()` and `pe.dump_dict()` [tests/pefile_test.py:40-42]()
3. **Control File Comparison**: Output is compared against corresponding `.dmp` control files [tests/pefile_test.py:52-68]()
4. **Difference Analysis**: Hash comparison and line-by-line diff analysis to identify changes [tests/pefile_test.py:70-149]()

Sources: [tests/pefile_test.py:29-154]()

### Tox Configuration Matrix

The `tox.ini` configuration defines test environments and execution parameters:

```
[testenv]
deps = pytest, coverage
commands = python -m coverage run -p -m pytest --ignore=./tests/pefile_test.py

[testenv:coverage]
basepython = python3.10
commands = coverage combine, coverage report -m, coverage json
```

Sources: [tox.ini:4-16]()

## CI/CD Pipeline Integration

The GitHub Actions workflow provides automated testing across multiple environments:

### Environment Matrix

| Python Version | Operating Systems | Special Configuration |
|----------------|-------------------|----------------------|
| 3.8, 3.9, 3.10, 3.11, 3.12 | ubuntu-latest, macos-latest, windows-latest | Standard testing |
| pypy3.9 | All OS variants | PyPy compatibility |
| 3.10 | ubuntu-latest | Coverage reporting enabled |

Sources: [.github/workflows/tests.yaml:10-27]()

### Security and Quality Gates

The pipeline implements security hardening and code quality checks:

- **Security Hardening**: `step-security/harden-runner` with egress policy auditing [.github/workflows/tests.yaml:30-33]()
- **Syntax Validation**: `flake8` checks for Python syntax errors and undefined names [.github/workflows/tests.yaml:44-49]()
- **External Test Data**: Integration with `erocarrera/pefile-tests` repository for additional test coverage [.github/workflows/tests.yaml:51-55]()

Sources: [.github/workflows/tests.yaml:30-55]()

### Coverage Reporting

Coverage analysis generates detailed reports and dynamic badges:

1. **Data Collection**: Coverage data collected during test execution using `coverage run -p` [.github/workflows/tests.yaml:61-66]()
2. **Report Generation**: Combined coverage report with JSON output for badge generation [.github/workflows/tests.yaml:96-101]()
3. **Badge Creation**: Dynamic coverage badge using `schneegans/dynamic-badges-action` [.github/workflows/tests.yaml:103-114]()

Sources: [.github/workflows/tests.yaml:68-115]()

## Development Workflow Integration

The testing infrastructure integrates with development workflows through:

- **Automated Triggering**: Tests execute on every push to the repository [.github/workflows/tests.yaml:3]()
- **Multi-Environment Validation**: Ensures compatibility across Python versions and operating systems
- **Regression Protection**: Comprehensive regression testing prevents functionality breaks
- **Quality Gates**: Code style and security checks maintain code quality standards

For detailed development environment setup procedures, see [Development Environment Setup](#4.3). For comprehensive CI/CD pipeline documentation, see [CI/CD Pipeline and Automation](#4.2).

Sources: [.github/workflows/tests.yaml:1-115](), [tests/pefile_test.py:1-661](), [tox.ini:1-24]()

---

