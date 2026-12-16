<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 8 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [tests/test_fntrace.cpp](tests/test_fntrace.cpp)
- [tests/test_fntrace.py](tests/test_fntrace.py)
- [tests/test_tdag.cpp](tests/test_tdag.cpp)
- [tests/test_tdag.py](tests/test_tdag.py)

</details>



This document covers the development workflow, testing infrastructure, and continuous integration setup for contributors working on PolyTracker itself. This includes how to set up a development environment, run tests, and understand the testing framework architecture.

For information about using PolyTracker to test and analyze other applications, see [Using PolyTracker](#4). For details on specific aspects of development, see [Build System Details](#8.1), [Testing Framework](#8.2), and [CI/CD and Release Process](#8.3).

## Development Workflow Overview

PolyTracker follows a standard GitHub-based development workflow with comprehensive automated testing. The development process involves building Docker containers, running test suites, and validating functionality across multiple example applications.

**Development Workflow Architecture**

```mermaid
graph TD
    DEV["Developer Changes"]
    PR["Pull Request"]
    BUILD["Docker Build"]
    TESTS["Test Suite"]
    EXAMPLES["Example Builds"]
    MERGE["Merge to Master"]
    RELEASE["Release Process"]

    DEV --> PR
    PR --> BUILD
    BUILD --> TESTS
    BUILD --> EXAMPLES
    TESTS --> MERGE
    EXAMPLES --> MERGE
    MERGE --> RELEASE

    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        FUNCTIONAL["Functional Tests"]
    end

    TESTS --> UNIT
    TESTS --> INTEGRATION
    TESTS --> FUNCTIONAL

    subgraph "Example Applications"
        MUPDF["mupdf"]
        POPPLER["poppler"]
        QPDF["qpdf"]
    end

    EXAMPLES --> MUPDF
    EXAMPLES --> POPPLER
    EXAMPLES --> QPDF
```

*Sources: .github/workflows/build.yml*

## Testing Infrastructure

PolyTracker uses `pytest` as its primary testing framework with custom fixtures and markers designed specifically for testing taint tracking functionality. The testing infrastructure is built around the concept of program traces generated from instrumented test programs.

**Testing Framework Architecture**

```mermaid
graph TB
    subgraph "Test Sources"
        TEST_CPP["test_tdag.cpp"]
        TEST_FN_CPP["test_fntrace.cpp"]
        OTHER_CPP["Other Test Programs"]
    end

    subgraph "pytest Framework"
        PYTEST["pytest Runner"]
        PROGRAM_TRACE["@pytest.mark.program_trace"]
        FIXTURES["Test Fixtures"]
    end

    subgraph "Test Categories"
        TDAG_TESTS["test_tdag.py"]
        FNTRACE_TESTS["test_fntrace.py"]
        OTHER_TESTS["Other Test Modules"]
    end

    subgraph "Core Testing Components"
        TDFILE["TDFile Testing"]
        TAINT_FOREST["TaintForest Testing"]
        IO_MAPPING["InputOutputMapping Testing"]
        CAVITY_DETECTION["Cavity Detection Testing"]
        FUNCTION_TRACING["Function Tracing Testing"]
    end

    TEST_CPP --> PROGRAM_TRACE
    TEST_FN_CPP --> PROGRAM_TRACE
    OTHER_CPP --> PROGRAM_TRACE

    PROGRAM_TRACE --> FIXTURES
    PYTEST --> FIXTURES
    FIXTURES --> TDAG_TESTS
    FIXTURES --> FNTRACE_TESTS
    FIXTURES --> OTHER_TESTS

    TDAG_TESTS --> TDFILE
    TDAG_TESTS --> TAINT_FOREST
    TDAG_TESTS --> IO_MAPPING
    TDAG_TESTS --> CAVITY_DETECTION
    FNTRACE_TESTS --> FUNCTION_TRACING
```

*Sources: tests/test_tdag.py, tests/test_fntrace.py*

The testing framework includes several key components:

### Custom Pytest Markers

The `@pytest.mark.program_trace` decorator is used to indicate tests that require a program trace from an instrumented test program. This marker automatically handles the instrumentation and execution of test programs to generate TDAG files for analysis.

### Test Programs

| Test Program | Purpose | Key Features |
|--------------|---------|--------------|
| `test_tdag.cpp` | TDAG functionality testing | File I/O, taint propagation, control flow effects |
| `test_fntrace.cpp` | Function tracing testing | Recursive function calls, entry/exit events |

*Sources: tests/test_tdag.cpp, tests/test_fntrace.cpp*

### Core Test Modules

The main test modules cover different aspects of PolyTracker's functionality:

- **TDAG Tests** ([tests/test_tdag.py:1-190]()): Comprehensive testing of TDAG file format, taint forest analysis, input/output mapping, and cavity detection
- **Function Trace Tests** ([tests/test_fntrace.py:1-26]()): Testing of function entry/exit event logging and function header parsing

## Continuous Integration Pipeline

PolyTracker uses GitHub Actions for continuous integration with a multi-stage pipeline that builds Docker images, runs tests, and validates example applications.

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to master"]
        PR["Pull Request"]
        TAG["Tag Creation"]
        MANUAL["workflow_dispatch"]
    end

    subgraph "Build Stage"
        CHECKOUT["actions/checkout@v3"]
        BUILDX["docker/setup-buildx-action@v2"]
        BUILD["docker/build-push-action@v4"]
        ARTIFACT["actions/upload-artifact@v4"]
    end

    subgraph "Test Stage"
        DOWNLOAD["actions/download-artifact@v4"]
        LOAD["docker load"]
        RUN_TESTS["pytest /polytracker/tests"]
    end

    subgraph "Example Builds"
        MATRIX["Strategy Matrix"]
        BUILD_MUPDF["Build mupdf"]
        BUILD_POPPLER["Build poppler"]
        BUILD_QPDF["Build qpdf"]
    end

    PUSH --> CHECKOUT
    PR --> CHECKOUT
    TAG --> CHECKOUT
    MANUAL --> CHECKOUT

    CHECKOUT --> BUILDX
    BUILDX --> BUILD
    BUILD --> ARTIFACT

    ARTIFACT --> DOWNLOAD
    DOWNLOAD --> LOAD
    LOAD --> RUN_TESTS

    BUILD --> MATRIX
    MATRIX --> BUILD_MUPDF
    MATRIX --> BUILD_POPPLER
    MATRIX --> BUILD_QPDF
```

*Sources: .github/workflows/build.yml*

### Pipeline Stages

The CI pipeline consists of three main jobs:

1. **build_linux** ([.github/workflows/build.yml:18-44]()): Builds the main PolyTracker Docker image and uploads it as an artifact
2. **run_tests** ([.github/workflows/build.yml:45-64]()): Downloads the Docker image and runs the test suite using `pytest`
3. **build_example** ([.github/workflows/build.yml:66-100]()): Builds example application Docker images using a matrix strategy

### Test Execution

Tests are executed within the PolyTracker Docker container to ensure a consistent environment. The test command `pytest /polytracker/tests` runs all tests in the tests directory, including the TDAG and function tracing test suites.

## Development Environment

### Docker-Based Development

PolyTracker development is primarily Docker-based, with the main development environment provided by the `trailofbits/polytracker:latest` image. This ensures consistency across development and CI environments.

### Running Tests Locally

To run tests locally, developers can use the same Docker-based approach as the CI pipeline:

```bash
# Build the Docker image
docker build -t trailofbits/polytracker:latest .

# Run the test suite
docker run trailofbits/polytracker:latest pytest /polytracker/tests
```

### Test Development Guidelines

When developing new tests, follow these patterns established in the existing test suite:

- Use the `@pytest.mark.program_trace` decorator for tests requiring instrumented programs
- Create corresponding C/C++ test programs in the `tests/` directory
- Test both positive and negative cases for taint tracking functionality
- Verify expected properties of generated TDAG files and analysis results

*Sources: tests/test_tdag.py, tests/test_fntrace.py, .github/workflows/build.yml*

---

