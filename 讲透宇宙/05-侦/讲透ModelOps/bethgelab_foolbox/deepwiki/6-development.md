<!-- source: DeepWiki mcp.deepwiki.com · repo bethgelab/foolbox · page 6 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [tests/requirements.txt](tests/requirements.txt)

</details>



This page provides essential information for contributors and developers of Foolbox, focusing on the development environment, testing framework, CI/CD pipeline, and contribution guidelines. For specific information about implementing custom attacks, see [Custom Attacks](#5.3).

## Development Environment Setup

Setting up a development environment for Foolbox involves installing the necessary dependencies and tools for development, testing, and code quality assurance.

### Prerequisites

Before starting development, ensure you have:

- Python 3.9 or 3.10
- Git
- pip (latest version)

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/bethgelab/foolbox.git
   cd foolbox
   ```

2. Install the package in development mode:
   ```bash
   pip install -e .
   ```

3. Install development dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install test dependencies:
   ```bash
   pip install -r tests/requirements.txt
   ```

5. Set up pre-commit hooks:
   ```bash
   pre-commit install
   ```

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install in Dev Mode\npip install -e ."]
    B --> C["Install Dev Dependencies\npip install -r requirements.txt"]
    C --> D["Install Test Dependencies\npip install -r tests/requirements.txt"]
    D --> E["Setup Pre-commit Hooks\npre-commit install"]
```

Sources: [requirements.txt](), [tests/requirements.txt](), [Makefile:51-57]()

## Development Workflow

The Foolbox development workflow follows standard practices for Python package development, with an emphasis on code quality and thorough testing across multiple backends.

### Code Style and Quality

Foolbox enforces strict code style and quality standards using:

- **Black**: For code formatting
- **Flake8**: For code linting
- **MyPy**: For static type checking with strict settings
- **isort**: For import sorting

You can run these tools locally:

```bash
# Format code with Black
make black

# Check formatting without modifying files
make blackcheck

# Run flake8 linting
make flake8

# Run type checking
make mypy
```

```mermaid
flowchart LR
    A["Write Code"] --> B["Format with Black\nmake black"]
    B --> C["Lint with Flake8\nmake flake8"] 
    C --> D["Type Check with MyPy\nmake mypy"]
    D --> E["Run Tests\nmake test"]
    E --> F["Submit Pull Request"]
```

Sources: [Makefile:33-49](), [setup.cfg:1-60]()

## Testing Framework

Foolbox has an extensive testing framework to ensure it works correctly across multiple machine learning backends. Tests are run using pytest with coverage reporting.

### Test Structure

Tests are organized to verify:

1. Core functionality
2. Framework compatibility (PyTorch, TensorFlow, JAX, NumPy)
3. Attack implementations
4. Model wrappers
5. Integration between components

### Running Tests

You can run tests with different configurations using the Makefile:

```bash
# Run all tests across all backends
make test

# Skip slow tests
make testskipslow

# Test only attack implementations
make testattacks
```

```mermaid
classDiagram
    class TestSystem {
        <<Overview>>
        pytest
        coverage reporting
        multiple backends
    }
    
    class TestTypes {
        Unit Tests
        Integration Tests
        Attack Tests
        Model Tests
    }
    
    class TestBackends {
        PyTorch
        TensorFlow
        JAX
        NumPy
        No Backend
    }
    
    TestSystem --> TestTypes
    TestSystem --> TestBackends
```

Sources: [Makefile:1-31](), [setup.cfg:60-89]()

## CI/CD Pipeline

Foolbox uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline ensures code quality, runs tests across different Python versions and backends, and handles releases.

### Test Workflow

The test workflow runs on:
- Push to master branch
- Pull requests

It performs the following steps:
1. Runs on Python 3.9 and 3.10
2. Tests with each backend (none, PyTorch, TensorFlow, JAX, NumPy)
3. Checks code formatting with Black
4. Runs linting with Flake8
5. Performs type checking with MyPy
6. Runs tests with pytest and generates coverage reports
7. Uploads coverage to Codecov and Coveralls

```mermaid
flowchart TD
    A["Push to master or Pull Request"] --> B["Setup Python & Dependencies"]
    B --> C["Code Quality Checks"]
    C --> D["Test Matrix"]
    D --> E["Coverage Reporting"]
    
    subgraph "Code Quality Checks"
        C1["Black Formatting Check"]
        C2["Flake8 Linting"]
        C3["MyPy Type Checking"]
    end
    
    subgraph "Test Matrix"
        D1["Python 3.9 + No Backend"]
        D2["Python 3.9 + PyTorch"]
        D3["Python 3.9 + TensorFlow"]
        D4["Python 3.9 + JAX"]
        D5["Python 3.9 + NumPy"]
        D6["Python 3.10 + No Backend"]
        D7["Python 3.10 + PyTorch"]
        D8["Python 3.10 + TensorFlow"]
        D9["Python 3.10 + JAX"]
        D10["Python 3.10 + NumPy"]
    end
    
    subgraph "Coverage Reporting"
        E1["Codecov"]
        E2["Coveralls"]
    end
```

Sources: [.github/workflows/tests.yml:1-112]()

### Documentation Workflow

A separate workflow builds the documentation:
1. Runs on push to master and pull requests
2. Installs the package and documentation requirements
3. Builds HTML documentation using Sphinx

### Release Workflow

The release workflow:
1. Triggers on release creation in GitHub
2. Builds the package using setuptools
3. Publishes to PyPI using twine

```mermaid
flowchart TD
    A["Create GitHub Release"] --> B["Setup Python 3.9"]
    B --> C["Install Build Tools"]
    C --> D["Build Package\npython setup.py sdist bdist_wheel"]
    D --> E["Upload to PyPI\ntwine upload dist/*"]
```

Sources: [.github/workflows/pypi.yml:1-27](), [Makefile:59-70]()

## Contributing Guidelines

When contributing to Foolbox, follow these guidelines to ensure your changes are accepted:

### Code Requirements

1. **Code Quality**: Ensure your code passes all quality checks (Black, Flake8, MyPy)
2. **Type Annotations**: Add type hints to all new functions and methods
3. **Tests**: Write tests for all new functionality
4. **Documentation**: Update documentation for any changes

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes following the code requirements
3. Run tests locally to ensure everything passes
4. Submit a pull request to the master branch
5. Address review comments and update your PR as needed

### Version Numbering

Foolbox follows semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Incompatible API changes
- MINOR: New features in a backward-compatible manner
- PATCH: Backward-compatible bug fixes

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Ensure Code Quality"]
    D --> E["Write Tests"]
    E --> F["Update Documentation"]
    F --> G["Submit Pull Request"]
    G --> H["Address Reviews"]
    H --> I["Merge to master"]
```

Sources: [.github/workflows/tests.yml:1-112](), [Makefile:51-57]()

## Development Tools

### Makefile Commands

The project includes a Makefile with useful commands for development:

| Command | Description |
|---------|-------------|
| `make test` | Run all tests across all backends |
| `make testskipslow` | Run tests but skip slow ones |
| `make testattacks` | Test only attack implementations |
| `make black` | Format code with Black |
| `make blackcheck` | Check formatting without changing files |
| `make flake8` | Run linting with Flake8 |
| `make mypy` | Run type checking with MyPy |
| `make install` | Install package in development mode |
| `make devsetup` | Set up pre-commit hooks |
| `make build` | Build package distribution |
| `make release` | Build and publish to PyPI |

Sources: [Makefile:1-95]()

## Continuous Integration Configuration

The CI system tests Foolbox against multiple Python versions and machine learning backends to ensure broad compatibility.

### Test Matrix

| Python Version | Backends Tested |
|----------------|----------------|
| 3.9 | none, PyTorch, TensorFlow, JAX, NumPy |
| 3.10 | none, PyTorch, TensorFlow, JAX, NumPy |

Sources: [.github/workflows/tests.yml:13-17]()

---

