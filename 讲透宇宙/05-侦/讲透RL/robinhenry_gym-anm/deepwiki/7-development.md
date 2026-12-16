<!-- source: DeepWiki mcp.deepwiki.com · repo robinhenry/gym-anm · page 7 Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_checks.yml](.github/workflows/ci_checks.yml)
- [.github/workflows/ci_release.yml](.github/workflows/ci_release.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to or work with the gym-anm codebase. It covers the development environment setup, build system, dependencies, testing, and CI/CD workflows. For information about using the package as a user, see [Quick Start Guide](#1.2).

## Development Environment Setup

Setting up a development environment for gym-anm involves configuring Poetry, installing dependencies, and setting up appropriate tools.

### Poetry Installation

gym-anm uses Poetry for dependency management and packaging. To set up the development environment:

1. Install Poetry following the [official installation instructions](https://python-poetry.org/docs/#installation)
2. Clone the repository:
```bash
git clone https://github.com/robinhenry/gym-anm
cd gym-anm
```
3. Install dependencies:
```bash
poetry install
```

This will create a virtual environment and install all dependencies, including development dependencies.

Sources: [pyproject.toml:1-59]()

### Editor Configuration

The project uses several tools for code quality and formatting:

- **Black**: For code formatting (line length: 120)
- **Mypy**: For static type checking
- **Pytest**: For testing

Configure your editor to use these tools for a better development experience.

Sources: [pyproject.toml:51-58]()

## Build System and Dependencies

```mermaid
graph TD
    subgraph "Build System"
        poetry["Poetry"]
        dynamic_versioning["Dynamic Versioning"]
        
        poetry --> dynamic_versioning
        dynamic_versioning --> version["Version from Git Tags"]
    end
    
    subgraph "Dependencies"
        main_deps["Main Dependencies"]
        dev_deps["Development Dependencies"]
        docs_deps["Documentation Dependencies"]
    end
    
    poetry --> main_deps
    poetry --> dev_deps
    poetry --> docs_deps
    
    main_deps --> numpy["numpy (^2.1)"]
    main_deps --> pandas["pandas (^2.0)"]
    main_deps --> cvxpy["cvxpy (^1.2.2)"]
    main_deps --> gymnasium["gymnasium (^1.0.0)"]
    main_deps --> websocket["websocket-client (0.56.0)"]
    main_deps --> websocket_server["websocket-server (0.4)"]
    main_deps --> requests["requests (^2.28.1)"]
    
    dev_deps --> black["black (^22.8.0)"]
    dev_deps --> mypy["mypy (^0.981)"]
    dev_deps --> pytest["pytest (^7.1.3)"]
    dev_deps --> pytest_cov["pytest-cov (^3.0.0)"]
    
    docs_deps --> sphinx["sphinx_rtd_theme (^3.0)"]
```

### Dependencies Management

gym-anm uses Poetry for dependency management. Dependencies are defined in the `pyproject.toml` file:

- **Core Dependencies**: Required for running the package
- **Development Dependencies**: Required for development and testing
- **Documentation Dependencies**: Required for building the documentation

To add a new dependency:
```bash
poetry add package-name
```

To add a development dependency:
```bash
poetry add --group dev package-name
```

Sources: [pyproject.toml:17-38]()

### Version Management

The project uses `poetry-dynamic-versioning` to automatically generate version numbers from git tags:

- When a new release is created on GitHub, the version is automatically derived from the git tag
- The pattern follows PEP 440 versioning style
- This ensures that the package version always matches the release tag

Sources: [pyproject.toml:39-45](), [pyproject.toml:47-49]()

## Testing

```mermaid
flowchart LR
    A["Write Tests"] --> B["Run Tests Locally"]
    B --> C{"All Tests Pass?"}
    C -->|"No"| D["Fix Issues"]
    D --> B
    C -->|"Yes"| E["Push to Repository"]
    E --> F["CI Runs Tests"]
    F --> G{"CI Tests Pass?"}
    G -->|"No"| D
    G -->|"Yes"| H["Merge Changes"]
```

### Running Tests

Tests are written using pytest and can be run using:

```bash
poetry run pytest
```

To run tests with coverage reporting:

```bash
poetry run pytest --cov
```

This will generate a coverage report showing which parts of the code are covered by tests.

### Test Coverage Configuration

Coverage is configured in the `pyproject.toml` file to only measure the `gym_anm` package:

```
[tool.coverage.run]
source = ["gym_anm"]
```

Sources: [pyproject.toml:57-58]()

### Writing Tests

Tests are located in the `tests/` directory. When adding new features, corresponding tests should be added to ensure functionality and prevent regressions.

## CI/CD Workflows

gym-anm uses GitHub Actions for continuous integration and deployment.

```mermaid
flowchart TD
    subgraph "Continuous Integration"
        push["Push to Repository"] --> ci["CI Workflow"]
        ci --> checks["Checks Job"]
        checks --> python_matrix["Python Matrix: 3.10, 3.11, 3.13"]
        python_matrix --> install["Install Poetry & Dependencies"]
        install --> black["Run Black Formatter Check"]
        black --> tests["Run Tests with Coverage"]
        tests --> coverage["Upload Coverage Reports"]
    end
    
    subgraph "Continuous Deployment"
        release["Create GitHub Release"] --> release_workflow["Release Workflow"]
        release_workflow --> build["Build Package"]
        build --> publish["Publish to PyPI"]
    end
```

### Continuous Integration

The CI workflow is triggered on every push to the repository. It performs the following actions:

1. Runs on multiple Python versions (3.10, 3.11, 3.13)
2. Installs dependencies using Poetry
3. Checks code formatting with Black
4. Runs tests with pytest and collects coverage information
5. Uploads coverage reports

This ensures that code changes maintain compatibility across Python versions and meet code quality standards.

Sources: [.github/workflows/ci_checks.yml:1-34]()

### Release Process

The release workflow is triggered when a new release is created on GitHub:

1. Builds the package using Poetry
2. Publishes the package to PyPI

To create a new release:

1. Create a new tag following semantic versioning (e.g., `v1.0.0`)
2. Create a GitHub release from this tag
3. The release workflow will automatically build and publish the package

Sources: [.github/workflows/ci_release.yml:1-33]()

## Documentation

gym-anm uses Sphinx for documentation with Read the Docs for hosting.

```mermaid
flowchart TD
    subgraph "Documentation Build"
        docs_source["Documentation Source"] --> rtd["Read the Docs"]
        rtd --> build_env["Build Environment"]
        build_env --> install_poetry["Install Poetry"]
        install_poetry --> configure_poetry["Configure Poetry"]
        configure_poetry --> install_deps["Install Dependencies with Docs Group"]
        install_deps --> sphinx["Build with Sphinx"]
        sphinx --> html["HTML Documentation"]
    end
```

### Building Documentation Locally

To build the documentation locally:

1. Install documentation dependencies:
   ```bash
   poetry install --with docs
   ```

2. Build the documentation:
   ```bash
   cd docs
   make html
   ```

3. View the documentation in your browser by opening `docs/build/html/index.html`

### Read the Docs Configuration

The project is configured to build documentation on Read the Docs using the configuration in `.readthedocs.yaml`:

1. Uses Ubuntu 22.04 as the build environment
2. Configures Python 3.11
3. Installs Poetry
4. Installs project dependencies with the `docs` group
5. Builds the documentation using Sphinx

Sources: [.readthedocs.yaml:1-28]()

## Contributing Guidelines

When contributing to gym-anm, please follow these guidelines:

1. **Code Style**: Follow PEP 8 and use Black for formatting
2. **Type Hints**: Add type hints to new code and run mypy for type checking
3. **Tests**: Add tests for new functionality and ensure existing tests pass
4. **Documentation**: Update documentation when changing or adding features
5. **Commit Messages**: Write clear and descriptive commit messages

### Pull Request Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests locally
5. Submit a pull request
6. Ensure CI checks pass
7. Address review comments

By following these development guidelines, you can contribute effectively to the gym-anm project and maintain code quality and compatibility.

---

