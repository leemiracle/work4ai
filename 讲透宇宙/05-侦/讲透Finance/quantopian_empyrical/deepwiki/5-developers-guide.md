<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/empyrical · page 5 Developers Guide · fetched 2026-11-12 -->

# Developers Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [LICENSE](LICENSE)
- [setup.py](setup.py)

</details>



This guide provides essential information for developers who want to contribute to or extend the empyrical library. It covers the development environment setup, code organization, testing infrastructure, and contribution workflow. For information about using the library's functionality, please refer to the [Core Statistical Functions](#2) documentation.

## Development Environment Setup

### Prerequisites

Before starting development on empyrical, ensure you have the following installed:

- Python (supports 2.7, 3.4, 3.5+)
- Git

### Installation for Development

To set up empyrical for development:

```bash
# Clone the repository
git clone https://github.com/quantopian/empyrical.git
cd empyrical

# Install in development mode with dev dependencies
pip install -e .[dev]
```

The development installation includes additional dependencies for testing and linting.

#### Dependencies

empyrical has the following dependencies:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| numpy | 1.9.2 | Numerical calculations |
| pandas | 0.16.1 | Time series data structures |
| scipy | 0.15.1 | Scientific calculations |
| six | - | Python 2/3 compatibility |
| pandas-datareader | 0.2 | Data acquisition |

**Development Dependencies:**

- nose (1.3.7) - Testing framework
- parameterized (0.6.1) - Parameterized testing
- flake8 (2.5.1) - Code linting

Sources: [setup.py:53-73]()

## Project Structure

```mermaid
graph TD
    subgraph "Package Structure"
        A["empyrical/"] --> B["__init__.py"]
        A --> C["stats.py"]
        A --> D["utils.py"]
        A --> E["perf_attrib.py"]
        A --> F["periods.py"]
        A --> G["tests/"]
        G --> H["test_stats.py"]
        G --> I["test_perf_attrib.py"]
        G --> J["test_utils.py"]
    end
    
    subgraph "Project Files"
        K["setup.py"]
        L[".travis.yml"]
        M["LICENSE"]
        N[".gitignore"]
    end
```

**Main Package Structure:**

- `__init__.py`: Package entry point, exports functions from other modules
- `stats.py`: Core statistical functions for performance and risk metrics
- `utils.py`: Utility functions supporting the main calculations
- `perf_attrib.py`: Performance attribution functionality
- `periods.py`: Time period handling constants and functions
- `tests/`: Contains all test modules that verify library functionality

Sources: [setup.py:87]()

## Testing

The empyrical library uses `nose` as its testing framework. Tests are organized in the `empyrical/tests/` directory, with separate test modules corresponding to the main modules.

### Running Tests

To run the complete test suite:

```bash
nosetests
```

To run specific test modules:

```bash
nosetests empyrical/tests/test_stats.py
```

### Testing Architecture

```mermaid
graph TD
    subgraph "Test Components"
        A["BaseTestCase"] --> B["TestStats"]
        A --> C["TestHelpers"]
        A --> D["TestPerfAttrib"]
        
        B --> E["TestStatsArrays"]
        B --> F["TestStatsIntIndex"]
    end
    
    subgraph "Test Data Flow"
        G["Test Input Data"] --> H["Test Proxies"]
        H --> I["Function Under Test"]
        I --> J["Assertions"]
    end
    
    subgraph "Proxy Pattern"
        K["ReturnTypeEmpyricalProxy"]
        L["ConvertPandasEmpyricalProxy"]
        M["PassArraysEmpyricalProxy"]
    end
```

The testing architecture uses a base test case class that implements common functionality, with specialized test classes inheriting from it. The proxy pattern is employed to test functions with different input types.

Sources: [.travis.yml:41](), [setup.py:53-56](), [setup.py:92]()

## Code Style and Linting

The project uses `flake8` for code style checking. The style guidelines follow standard Python PEP 8 conventions.

To run the linter:

```bash
flake8 .
```

Sources: [.travis.yml:38](), [setup.py:71]()

## Continuous Integration

### Travis CI Configuration

empyrical uses Travis CI for continuous integration. The configuration tests multiple Python versions with various dependency versions to ensure compatibility.

```mermaid
flowchart TD
    A["Travis CI Build"] --> B["Environment Setup"]
    B --> C["Install Dependencies"]
    C --> D["Lint Code"]
    D --> E["Run Tests"]
    E --> F["Build Success/Failure"]
    
    subgraph "Test Matrix"
        G["Python 2.7 + older deps"]
        H["Python 3.6 + newer deps"]
        I["Python 3.6 + older deps"]
        J["Python 3.7 + newer deps"]
    end
```

The Travis CI build process:
1. Sets up the environment with the specified Python version
2. Installs dependencies using conda and pip
3. Runs flake8 for code style checking
4. Executes the test suite with nosetests
5. Reports build success or failure

Sources: [.travis.yml:1-49]()

## Development Workflow

### Contribution Process

```mermaid
sequenceDiagram
    participant D as Developer
    participant R as Repository
    participant CI as Travis CI
    
    D->>D: Fork repository
    D->>D: Create feature branch
    D->>D: Make changes
    D->>D: Run tests locally
    D->>R: Submit pull request
    R->>CI: Trigger CI build
    CI->>R: Report build status
    R->>D: Request changes if needed
    R->>R: Merge if approved
```

To contribute to the empyrical library:

1. Fork the repository
2. Create a feature branch
3. Make your changes, adding tests for new functionality
4. Ensure all tests pass and code meets style guidelines
5. Submit a pull request to the main repository
6. Address any feedback from maintainers

Sources: [.travis.yml:47-49]()

## Packaging and Release

### Building the Package

The project uses setuptools for packaging. To build a distribution package:

```bash
python setup.py sdist bdist_wheel
```

### Package Configuration

The package configuration is defined in `setup.py`, which specifies:

- Package metadata (name, description, author)
- Version information (using versioneer)
- Dependencies
- Package structure
- Test requirements

Sources: [setup.py:16-93]()

## License

empyrical is licensed under the Apache License, Version 2.0. All contributions to the project must be compatible with this license.

Sources: [LICENSE:1-201](), [setup.py:35]()

---

