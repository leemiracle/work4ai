<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 8 Developer Guide · fetched 2026-11-28 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.bumpversion.cfg](python/.bumpversion.cfg)
- [python/.pre-commit-config.yaml](python/.pre-commit-config.yaml)
- [python/Makefile](python/Makefile)
- [python/docs/conf.py](python/docs/conf.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/smoketest.py](python/tests/smoketest.py)

</details>



This guide provides essential information for developers contributing to the whylogs codebase. It covers the development environment setup, code organization, build processes, testing, and release procedures. For information about using whylogs in your applications, see [Overview](#1).

## Development Environment Setup

### Prerequisites

```mermaid
graph TD
    A["Python 3.7+"] --> D["Development Environment"]
    B["Poetry"] --> D
    C["Protocol Buffers compiler (protoc)"] --> D
    E["Git"] --> D
```

Sources: [python/pyproject.toml:12-21]()

### Installation Steps

1. Clone the repository and navigate to the Python directory:
   ```bash
   git clone https://github.com/whylabs/whylogs.git
   cd whylogs/python
   ```

2. Install Poetry (if not already installed):
   ```bash
   make install-poetry
   ```

3. Install all dependencies:
   ```bash
   make install
   ```

This will install whylogs with all optional dependencies for development.

Sources: [python/Makefile:39-42](), [python/Makefile:166-168]()

## Code Organization

The whylogs codebase follows a modular architecture that aligns with the systems described in the system architecture diagrams.

```mermaid
graph TD
    subgraph "whylogs Package Structure"
        A["whylogs"] --> B["core"]
        A --> C["api"]
        A --> D["viz"]
        A --> E["migration"]
        A --> F["experimental"]
        
        B --> B1["proto"]
        B --> B2["datasetprofile.py"]
        B --> B3["metrics/"]
        B --> B4["schema/"]
        
        C --> C1["logger/"]
        C --> C2["writers/"]
        
        D --> D1["visualizer.py"]
        D --> D2["drift/"]
    end
```

Sources: [python/pyproject.toml:8-9]()

## Development Workflow

The standard development workflow follows this pattern:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["make install"]
    B --> C["Implement Feature/Fix"]
    C --> D["make pre-commit"]
    D --> E{"Checks Pass?"}
    E -->|"No"| C
    E -->|"Yes"| F["make test"]
    F --> G{"Tests Pass?"}
    G -->|"No"| C
    G -->|"Yes"| H["Submit PR"]
```

Sources: [python/Makefile:22-29](), [python/Makefile:149-156]()

## Build and Test Processes

### Building the Package

To build the whylogs package:

```bash
make dist
```

This generates distribution files in the `dist/` directory.

Sources: [python/Makefile:90-104]()

### Running Tests

```bash
# Run all unit tests
make test

# Run notebook tests
make test-notebooks

# Run tests with system Python instead of Poetry's virtual environment
make test-system-python
```

Sources: [python/Makefile:149-160]()

### Code Quality Checks

The project uses a comprehensive set of pre-commit hooks for code quality:

```bash
make pre-commit
```

This runs:
- black (code formatter)
- flake8 (linter)
- isort (import sorter)
- mypy (type checker)
- pyright (type checker for experimental code)
- prettier (formatter for non-Python files)
- Other quality checks

You can also run specific checks:

```bash
# Fix formatting issues
make format-fix

# Run linting and fix issues
make lint-fix

# Fix all formatting and linting issues
make fix
```

Sources: [python/Makefile:24-28](), [python/.pre-commit-config.yaml:1-59]()

## Release Process

### Versioning

The project uses semantic versioning. The version is tracked in multiple files:
- pyproject.toml
- tests/smoketest.py
- docs/conf.py
- Makefile

Version updates are managed using `bumpversion`:

```bash
# Increment patch version (1.x.y → 1.x.y+1)
make bump-patch

# Increment minor version (1.x.y → 1.x+1.0)
make bump-minor

# Increment major version (1.x.y → 2.0.0)
make bump-major

# Remove development suffix
make bump-release
```

Sources: [python/.bumpversion.cfg:1-30](), [python/Makefile:47-65]()

### Build and Release Workflow

```mermaid
flowchart TD
    A["make bump-patch/minor/major"] --> B["make release"]
    B --> C["make publish"]
    C --> D["Git Tag & GitHub Release"]
    
    subgraph "release command"
        E["install"] --> F["pre-commit"]
        F --> G["test"]
        G --> H["dist"]
    end
    
    B --> E
```

Sources: [python/Makefile:22](), [python/Makefile:68-70]()

## Documentation

### Building Documentation

To build the documentation:

```bash
make docs
```

To run a live documentation server during development:

```bash
make livedocs
```

The documentation is built using Sphinx with several extensions, including auto-API generation, nbsphinx for notebooks, and other formatting plugins.

Sources: [python/Makefile:92-98](), [python/docs/conf.py:16-101]()

## Protocol Buffer Management

The project uses Protocol Buffers for serialization. The protobuf files are defined in a separate directory and compiled into Python code.

```mermaid
flowchart LR
    A["Proto Files (.proto)"] --> B["protoc compiler"]
    B --> C["Generated Python Code"]
    B --> D["Generated Type Stubs (.pyi)"]
    
    subgraph "Protocol Buffer Build Process"
        B
    end
```

To generate or update the Python code from protocol buffer definitions:

```bash
make proto
```

Sources: [python/Makefile:106-127]()

## Development Tools

### Jupyter Integration

For development in Jupyter notebooks:

```bash
make jupyter-kernel
```

This registers a kernel with Jupyter that uses the development environment.

Sources: [python/Makefile:175-177]()

## Testing Framework

whylogs uses pytest for unit testing and has additional infrastructure for notebook testing:

```mermaid
graph TD
    subgraph "Testing Framework"
        A["pytest"] --> B["Unit Tests"]
        A --> C["Notebook Tests"]
        A --> D["Integration Tests"]
        
        B --> B1["tests/ directory"]
        C --> C1["test_notebooks/ directory"]
        D --> D1["Specific framework tests"]
    end
```

The testing configuration includes several pytest plugins:
- pytest-cov (for coverage reporting)
- pytest-mock (for mocking)
- pytest-spark (for Spark integration testing)
- pytest-xdist (for parallel test execution)

Sources: [python/pyproject.toml:161-189](), [python/pyproject.toml:239-252]()

## Dependency Management

whylogs organizes its dependencies into several optional groups:

| Group | Purpose | Key Dependencies |
|-------|---------|-----------------|
| core | Essential functionality | protobuf, whylogs-sketching |
| viz | Visualization | numpy, scipy, pybars3 |
| datasets | Data processing | pandas |
| spark | Apache Spark integration | pyspark, pyarrow |
| mlflow | MLflow integration | mlflow-skinny |
| image | Image data support | Pillow |
| embeddings | Embedding vectors | scikit-learn |
| proc | Process-based logging | faster-fifo, orjson |
| docs | Documentation | sphinx, nbsphinx |

Sources: [python/pyproject.toml:12-159]()

## Code Style Standards

The project enforces code style through multiple tools:

1. **Black** for code formatting with a line length of 120 characters
2. **isort** for import sorting
3. **flake8** for linting
4. **mypy** and **pyright** for static type checking

Configuration for these tools is defined in `pyproject.toml` and specific configuration files.

Sources: [python/pyproject.toml:196-306](), [python/.pre-commit-config.yaml:1-59]()

## Continuous Integration

The project uses GitHub Actions for continuous integration. Common CI steps include:

1. Running tests on multiple Python versions
2. Checking code quality
3. Building and testing the package
4. Building documentation
5. Testing notebook examples
6. Publishing releases to PyPI

## Conclusion

The whylogs development environment is designed to maintain high code quality through automated tools and testing. By following the workflows and processes outlined in this guide, contributors can ensure their changes integrate smoothly with the codebase.

For more detailed information about specific subsystems, refer to the corresponding wiki pages in the documentation.

---

