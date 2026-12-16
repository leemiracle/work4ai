<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 8 Development and Testing · fetched 2026-11-12 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/stratanalyzer.rst](doc/stratanalyzer.rst)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [pyalgotrade/__init__.py](pyalgotrade/__init__.py)
- [pyalgotrade/stratanalyzer/drawdown.py](pyalgotrade/stratanalyzer/drawdown.py)
- [pyalgotrade/stratanalyzer/sharpe.py](pyalgotrade/stratanalyzer/sharpe.py)
- [release-checklist.txt](release-checklist.txt)
- [setup.py](setup.py)
- [testcases/common.py](testcases/common.py)
- [testcases/doc_test.py](testcases/doc_test.py)
- [testcases/logger_test.py](testcases/logger_test.py)
- [travis/Dockerfile](travis/Dockerfile)

</details>



This page provides a comprehensive overview of the development and testing processes used in PyAlgoTrade. It covers the development environment setup, testing framework, continuous integration pipeline, and release management workflow. For information about implementing trading strategies, see [Strategies and Positions](#2.1), and for optimization techniques, see [Strategy Optimization](#5.2).

## Development Environment

PyAlgoTrade supports both Python 2.7 and Python 3.7 environments. The project uses a variety of dependencies that need to be installed for development.

### Dependencies

PyAlgoTrade requires several key libraries to function properly:

| Dependency | Purpose |
|------------|---------|
| NumPy/SciPy | Numerical computations and statistics |
| matplotlib | Plotting and visualization |
| pytz | Timezone handling |
| dateutil | Date manipulation utilities |
| requests | HTTP requests handling |
| ws4py | WebSocket client for live data |
| tornado | Asynchronous networking |
| tweepy | Twitter API integration |
| TA-Lib (optional) | Technical analysis functions |

These dependencies are defined in the setup script [setup.py:58-73]().

### Docker Development Environment

PyAlgoTrade provides Docker images to simplify development environment setup. This ensures consistency across development environments and eliminates "works on my machine" issues.

```mermaid
flowchart TD
    subgraph "Docker Development Environment"
        A["Docker Images"] --> B["Python 2.7 Image"]
        A --> C["Python 3.7 Image"]
        
        B --> D["Development Environment"]
        C --> D
        
        D --> E["Dependencies"]
        D --> F["PyAlgoTrade Source"]
        
        E --> G["Core Dependencies"]
        E --> H["Testing Dependencies"]
        
        G --> I["NumPy/SciPy"]
        G --> J["matplotlib"]
        G --> K["Other Libraries"]
        
        H --> L["tox"]
        H --> M["coverage"]
    end
```

The Docker images are built using [docker/Dockerfile]() and the build process is automated with [docker/build.sh](). The Docker images for development and testing are versioned and tagged according to the PyAlgoTrade version and Python version.

Sources: [docker/Dockerfile](), [docker/build.sh](), [setup.py](), [README.md]()

## Testing Framework

PyAlgoTrade employs a comprehensive testing framework to ensure code quality and functionality. The tests are organized by component and include unit tests, integration tests, and documentation tests.

### Test Organization

```mermaid
flowchart TD
    subgraph "Testing Framework"
        A["Tests"] --> B["Unit Tests"]
        A --> C["Integration Tests"]
        A --> D["Documentation Tests"]
        
        B --> E["Component Tests"]
        B --> F["Utility Tests"]
        
        C --> G["Strategy Tests"]
        C --> H["Feed Tests"]
        
        D --> I["Tutorial Tests"]
        D --> J["Sample Strategy Tests"]
        
        K["Common Test Utilities"] --> B
        K --> C
        K --> D
    end
```

The test cases are primarily located in the `testcases` directory. PyAlgoTrade uses Python's unittest framework for writing and running tests.

### Testing Utilities

PyAlgoTrade includes several utilities to simplify writing tests:

| Utility | Purpose |
|---------|---------|
| `common.run_cmd` | Executes shell commands and captures output |
| `common.run_python_code` | Runs Python code snippets |
| `common.run_sample_module` | Runs sample modules |
| `common.CopyFiles` | Context manager for file operations during tests |
| `common.TmpDir` | Context manager for temporary directories |

These utilities are defined in [testcases/common.py]() and are used throughout the test suite.

### Documentation Testing

PyAlgoTrade ensures that all code examples in documentation work as expected through comprehensive testing of tutorials and sample strategies:

```mermaid
flowchart LR
    A["Documentation Tests"] --> B["Tutorial Tests"]
    A --> C["Sample Strategy Tests"]
    
    B --> D["Tutorial 1"]
    B --> E["Tutorial 2"]
    B --> F["Tutorial 3"]
    B --> G["Tutorial 4"]
    
    C --> H["SMA Crossover"]
    C --> I["RSI2 Strategy"]
    C --> J["Bollinger Bands"]
    C --> K["Event Study"]
    C --> L["Market Timing"]
```

The documentation tests verify that the output of examples matches expected results, ensuring that all examples remain valid as the codebase evolves. These tests are defined in [testcases/doc_test.py]().

Sources: [testcases/common.py](), [testcases/doc_test.py](), [testcases/logger_test.py]()

## Continuous Integration

PyAlgoTrade uses Travis CI for continuous integration to automatically test changes and ensure code quality.

### CI/CD Pipeline

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant TravisCI
    participant Docker
    participant Coveralls
    
    Developer->>GitHub: Push code
    GitHub->>TravisCI: Trigger build
    TravisCI->>Docker: Pull test image
    TravisCI->>Docker: Build test container
    TravisCI->>Docker: Run tests
    Docker-->>TravisCI: Test results
    TravisCI->>Coveralls: Report coverage
    Coveralls-->>GitHub: Update coverage badge
    TravisCI-->>GitHub: Update build status
```

The CI pipeline is defined in [.travis.yml]() and uses Docker to create isolated test environments. This ensures consistent testing across different environments.

### Docker in CI

The CI process uses Docker to create isolated testing environments:

```mermaid
flowchart TD
    subgraph "CI Docker Setup"
        A["Travis CI"] --> B["Pull Docker Image"]
        B --> C["Build Test Container"]
        C --> D["Copy Source Code"]
        D --> E["Run Tests"]
        E --> F["Extract Coverage Data"]
        F --> G["Report to Coveralls"]
    end
```

The Docker image for CI is defined in [travis/Dockerfile]() and the test execution process is managed by the Travis configuration in [.travis.yml]().

Sources: [.travis.yml](), [travis/Dockerfile]()

## Release Management

PyAlgoTrade follows a structured release process to ensure quality and consistency.

### Release Process

```mermaid
flowchart TD
    A["Pre-Release Checks"] --> B["Run flake8"]
    A --> C["Run Tests"]
    A --> D["Check Coverage"]
    
    B --> E["Version Updates"]
    C --> E
    D --> E
    
    E --> F["Update __init__.py"]
    E --> G["Update setup.py"]
    E --> H["Update Dockerfiles"]
    E --> I["Update doc/conf.py"]
    
    F --> J["Build/Test Documentation"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Verification Tests"]
    K --> L["Package and Upload"]
    L --> M["Tag Release"]
    M --> N["Announce Release"]
```

The release process is documented in [release-checklist.txt]() and includes steps for ensuring code quality, updating version numbers, and verifying functionality before release.

### Version Management

Version numbers are maintained in several files that must be updated during the release process:

| File | Purpose |
|------|---------|
| `pyalgotrade/__init__.py` | Main package version |
| `setup.py` | Package metadata version |
| `doc/conf.py` | Documentation version |
| `docker/Dockerfile` | Docker image version |
| `docker/build.sh` | Docker build script version |
| `travis/Dockerfile` | CI Docker image version |

These files must be synchronized to ensure consistent versioning across the codebase.

Sources: [release-checklist.txt](), [pyalgotrade/__init__.py](), [setup.py](), [doc/conf.py]()

## Code Quality Tools

PyAlgoTrade uses several tools to maintain code quality throughout the development process.

### Static Analysis

The project uses flake8 for static code analysis to identify potential issues and enforce coding standards. This is part of the release checklist as shown in [release-checklist.txt:3]().

### Code Coverage

Code coverage is tracked using coverage.py and reported through Coveralls. The release checklist requires a minimum coverage threshold of 89% as noted in [release-checklist.txt:5]().

The coverage configuration is defined in a coverage.cfg file, which is referenced in the Travis CI configuration.

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        A["flake8"] --> B["Static Analysis"]
        C["coverage.py"] --> D["Code Coverage"]
        E["Coveralls"] --> F["Coverage Reporting"]
        
        B --> G["Pre-Release Checks"]
        D --> G
        F --> H["CI Feedback"]
    end
```

Sources: [release-checklist.txt](), [.travis.yml]()

## Sample Test Case Implementation

A typical test case in PyAlgoTrade extends the common TestCase class and uses utilities from the common module. Here's how test cases are structured:

```mermaid
classDiagram
    class TestCase {
        +setUp()
        +tearDown()
        +test_method1()
        +test_method2()
    }
    
    class CommonTestCase {
        +run_cmd()
        +run_python_code()
        +run_sample_module()
        +head_file()
        +tail_file()
    }
    
    class TutorialsTestCase {
        +testTutorial1()
        +testTutorial2()
        +testTutorial3()
        +testTutorial4()
    }
    
    class StratAnalyzerTestCase {
        +testSampleStrategyAnalyzer()
    }
    
    CommonTestCase <-- TestCase
    TestCase <-- TutorialsTestCase
    TestCase <-- StratAnalyzerTestCase
```

Test cases typically follow patterns such as:
1. Setup test environment (copying files, etc.)
2. Run test code
3. Assert expected results
4. Cleanup test environment

The majority of tests verify that code examples produce expected outputs to ensure they remain valid as the codebase evolves.

Sources: [testcases/doc_test.py](), [testcases/common.py]()

## Development Workflow

The typical development workflow for PyAlgoTrade follows this pattern:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Setup Environment"]
    B --> C["Implement Feature/Fix"]
    C --> D["Write Tests"]
    D --> E["Run Local Tests"]
    E -->|Tests Pass| F["Submit PR"]
    E -->|Tests Fail| C
    F --> G["CI Tests"]
    G -->|Tests Pass| H["Code Review"]
    G -->|Tests Fail| C
    H -->|Approved| I["Merge"]
    H -->|Changes Requested| C
```

When developing for PyAlgoTrade, developers should always:
1. Ensure tests cover new functionality
2. Verify that documentation remains accurate
3. Run the test suite locally before submitting a pull request
4. Ensure code quality by running flake8

Sources: [README.md](), [release-checklist.txt]()

## Docker Testing Environment

PyAlgoTrade uses Docker extensively for testing to ensure consistency across environments.

### Docker Testing Structure

```mermaid
flowchart TD
    subgraph "Docker Testing"
        A["pyalgotrade_testcases Container"] --> B["Source Code Mount"]
        A --> C["Test Dependencies"]
        
        B --> D["PyAlgoTrade Source"]
        B --> E["Testcases"]
        B --> F["Samples"]
        
        C --> G["Tox"]
        C --> H["Python Environment"]
        
        G --> I["Run Tests"]
        H --> I
        D --> I
        E --> I
        F --> I
        
        I --> J["Test Results"]
        I --> K["Coverage Data"]
    end
```

The Docker testing environment is configured in [travis/Dockerfile]() and executed through Travis CI as defined in [.travis.yml](). The Docker container runs tests in an isolated environment to ensure reproducibility.

Sources: [.travis.yml](), [travis/Dockerfile]()

## Generating Documentation

PyAlgoTrade documentation is built using Sphinx, a popular documentation generator for Python projects.

### Documentation Generation Process

```mermaid
flowchart LR
    A["Source Code"] --> B["Docstrings"]
    C["RST Files"] --> D["Sphinx"]
    B --> D
    D --> E["HTML Documentation"]
    D --> F["PDF Documentation"]
    
    subgraph "Documentation Sources"
        G["Code Comments"]
        H["Tutorial RST"]
        I["API Reference RST"]
        J["Sample Code"]
    end
    
    G --> B
    H --> C
    I --> C
    J --> C
```

The Sphinx configuration is defined in [doc/conf.py](). Documentation is generated from a combination of docstrings in the source code and RST (reStructuredText) files in the doc directory.

Sources: [doc/conf.py](), [doc/stratanalyzer.rst]()

## Summary

PyAlgoTrade maintains code quality through a combination of:

1. Comprehensive test suite with high code coverage
2. Continuous integration with Travis CI
3. Docker-based testing for environment consistency
4. Documentation testing to ensure examples remain valid
5. Static code analysis with flake8
6. Structured release process with quality checks

This development and testing infrastructure ensures that PyAlgoTrade remains reliable and consistent across different environments and use cases.

Sources: [.travis.yml](), [setup.py](), [release-checklist.txt](), [testcases/common.py](), [testcases/doc_test.py]()

---

