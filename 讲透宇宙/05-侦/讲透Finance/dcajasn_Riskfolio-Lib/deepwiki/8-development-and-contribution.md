<!-- source: DeepWiki mcp.deepwiki.com · repo dcajasn/Riskfolio-Lib · page 8 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [LICENSE-XL.txt](LICENSE-XL.txt)
- [_config.yml](_config.yml)
- [continuous_integration/install_dependencies.sh](continuous_integration/install_dependencies.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/Makefile](docs/source/Makefile)
- [docs/source/conf.py](docs/source/conf.py)
- [pyproject.toml](pyproject.toml)
- [riskfolio/src/GerberStatistic.py](riskfolio/src/GerberStatistic.py)
- [setup.py](setup.py)

</details>



This document outlines the processes and tools for developers who want to contribute to Riskfolio-Lib, a Python library for portfolio optimization and quantitative strategic asset allocation. It covers the development environment setup, build system, continuous integration pipeline, documentation system, and contribution guidelines. For information about the library's features and usage, see [Overview](#1).

## Table of Contents

1. [Development Environment Setup](#development-environment-setup)
2. [Build System](#build-system)
3. [Continuous Integration and Deployment](#continuous-integration-and-deployment)
4. [Documentation System](#documentation-system)
5. [Contributing Guidelines](#contributing-guidelines)

## Development Environment Setup

### Python Compatibility

Riskfolio-Lib supports Python 3.9 and newer versions. The library is regularly tested on Python 3.9, 3.10, 3.11, 3.12, and 3.13.

### Dependencies

To set up a development environment, you'll need to install the following dependencies:

```bash
# Core dependencies
pip install numpy>=1.24.0 scipy>=1.10.0 pandas>=2.0.0 matplotlib>=3.8.0
pip install clarabel>=0.6.0 cvxpy>=1.5.2
pip install scikit-learn>=1.3.0 statsmodels>=0.13.5 arch>=7.0
pip install xlsxwriter>=3.1.2 networkx>=3.0 astropy>=5.1 pybind11>=2.10.1

# Development dependencies
pip install pytest pytest-cov hypothesis
```

For building documentation locally, additional dependencies are required:

```bash
pip install -r docs/requirements.txt
```

Sources: [setup.py:41-55](), [docs/requirements.txt:1-26](), [continuous_integration/install_dependencies.sh:12-21]()

### Development Workflow

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        A["Fork Repository"] --> B["Clone Repository"]
        B --> C["Setup Environment"]
        C --> D["Create Branch"]
        D --> E["Implement Changes"]
        E --> F["Run Tests"]
        F --> G{Tests Pass?}
        G -->|No| E
        G -->|Yes| H["Create Pull Request"]
        H --> I["CI Runs Tests"]
        I --> J{CI Passes?}
        J -->|No| E
        J -->|Yes| K["Review Process"]
        K --> L{Approved?}
        L -->|No| E
        L -->|Yes| M["Merge to Master"]
    end
```

Sources: [.github/workflows/build.yml:1-17]()

## Build System

Riskfolio-Lib uses a hybrid Python/C++ build system leveraging pybind11 for performance-critical operations. The build process compiles C++ extensions and creates Python packages.

### Package Structure

```mermaid
graph TD
    subgraph "Riskfolio-Lib Package Structure"
        A["riskfolio/"] --> B["riskfolio/src/"]
        A --> C["riskfolio/external/"]
        B --> D["Core Python Modules<br>Portfolio.py, HCPortfolio.py, etc."]
        C --> E["C++ Extensions<br>cpp_functions_bindings.cpp"]
    end
```

Sources: [setup.py:57-61](), [setup.py:101-115]()

### Building from Source

The package can be built from source using setuptools:

```bash
# Clone the repository
git clone https://github.com/dcajasn/Riskfolio-Lib.git
cd Riskfolio-Lib

# Install in development mode
pip install -e .
```

The build system automatically compiles the C++ extensions during installation. The `setup.py` file handles the compilation process, using Eigen and Spectra C++ libraries for performance optimization.

Sources: [setup.py:80-141](), [pyproject.toml:18-25]()

## Continuous Integration and Deployment

Riskfolio-Lib uses GitHub Actions for continuous integration and deployment, ensuring code quality and compatibility across multiple platforms and Python versions.

### CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["Pull Request/Push"] --> B["GitHub Actions Workflow"]
        B --> C["Build & Test Matrix"]
        C --> D["Ubuntu 20.04"]
        C --> E["macOS 13"]
        C --> F["Windows 2022"]
        D & E & F --> G["Python 3.9"]
        D & E & F --> H["Python 3.10"]
        D & E & F --> I["Python 3.11"]
        D & E & F --> J["Python 3.12"]
        D & E & F --> K["Python 3.13"]
        G & H & I & J & K --> L["Build Wheels"]
        L --> M{Is Tagged Release?}
        M -->|No| N["Store Artifacts"]
        M -->|Yes| O["Deploy to PyPI"]
    end
```

Sources: [.github/workflows/build.yml:28-38](), [.github/workflows/build.yml:72-141]()

### Testing Across Platforms

The CI system tests the codebase on three major operating systems (Linux, macOS, Windows) and five Python versions (3.9-3.13). This comprehensive testing ensures that the library works consistently across different environments.

For each platform and Python version combination, the CI process:
1. Sets up the environment
2. Installs dependencies
3. Builds the package
4. Creates distribution packages (wheels)
5. For tagged releases, automatically publishes to PyPI

Sources: [.github/workflows/build.yml:28-68](), [continuous_integration/install_dependencies.sh:1-64]()

## Documentation System

Riskfolio-Lib uses Sphinx to generate its documentation, which is hosted on ReadTheDocs.

### Documentation Structure

```mermaid
graph TD
    subgraph "Documentation System"
        A["docs/source/"] --> B["conf.py<br>Sphinx Configuration"]
        A --> C["RST Files<br>Documentation Content"]
        A --> D["API Reference<br>Auto-generated"]
        B & C & D --> E["Sphinx Build Process"]
        E --> F["HTML Documentation"]
        E --> G["PDF Documentation"]
        F & G --> H["ReadTheDocs Hosting"]
    end
```

Sources: [docs/source/conf.py:1-57](), [.readthedocs.yaml:1-22](), [docs/source/Makefile:1-194]()

### Building Documentation Locally

To build the documentation locally:

```bash
# Navigate to the docs directory
cd docs/source

# Build HTML documentation
make html

# The built documentation will be in ../build/sphinx/html/
```

The documentation system uses several Sphinx extensions to enhance the output, including:
- `sphinx.ext.autodoc` and `sphinx.ext.autosummary` for API documentation
- `sphinx.ext.mathjax` for mathematical equations
- `sphinx.ext.napoleon` for Google-style docstrings
- `sphinxcontrib.bibtex` for bibliography and citations

Sources: [docs/source/conf.py:39-57](), [docs/source/Makefile:62-66]()

### ReadTheDocs Integration

The documentation is automatically built and published to ReadTheDocs when changes are pushed to the repository. The configuration is controlled by the `.readthedocs.yaml` file.

Sources: [.readthedocs.yaml:1-22](), [docs/source/conf.py:95-114]()

## Contributing Guidelines

### Code Style and Standards

Riskfolio-Lib uses the following tools for code quality:
- `ruff` for linting and code formatting

Python code should follow standard Python conventions with the specific configurations defined in `pyproject.toml`.

Sources: [pyproject.toml:1-16]()

### Pull Request Process

1. Fork the repository and create a branch for your feature or bugfix
2. Implement your changes, ensuring all tests pass
3. Add new tests for any new functionality
4. Create a pull request to the `master` branch
5. Wait for the CI process to complete and for maintainers to review your changes

All pull requests undergo automated testing on multiple platforms and Python versions through the GitHub Actions workflow.

Sources: [.github/workflows/build.yml:4-16]()

### Versioning

Riskfolio-Lib follows a semantic versioning approach (MAJOR.MINOR.MICRO):

```python
MAJOR = 7
MINOR = 0
MICRO = 0
VERSION = '%d.%d.%d' % (MAJOR, MINOR, MICRO)
```

When contributing, be aware of the impact your changes might have on version increments:
- MAJOR: Incompatible API changes
- MINOR: Added functionality in a backward-compatible manner
- MICRO: Backward-compatible bug fixes

Sources: [setup.py:9-12]()

### C++ Extensions

When contributing to C++ extensions:

1. Understand the binding mechanism using pybind11
2. Ensure your code is optimized and works across platforms
3. Test on all supported operating systems if possible

The C++ code uses the Eigen library for linear algebra and the Spectra library for eigenvalue computations.

Sources: [setup.py:95-115]()

## Community and Support

For questions and support:
- Open an issue on GitHub: https://github.com/dcajasn/Riskfolio-Lib/issues
- Refer to the documentation: https://riskfolio-lib.readthedocs.io/

For more detailed information about the build system, documentation system, and testing framework, refer to the specific Wiki sections [Build System](#8.1), [Documentation System](#8.2), and [Testing and Quality Assurance](#8.3).

---

