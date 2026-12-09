<!-- source: DeepWiki mcp.deepwiki.com · repo deepchecks/deepchecks · page 7 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/scripts/update_version.sh](.github/scripts/update_version.sh)
- [.github/workflows/benchmark-history.yml](.github/workflows/benchmark-history.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/conda_publish.yml](.github/workflows/conda_publish.yml)
- [.github/workflows/docs-generation.yml](.github/workflows/docs-generation.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/label-new-issue.yml](.github/workflows/label-new-issue.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/pr.yaml](.github/workflows/pr.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.licenserc_fix.yaml](.licenserc_fix.yaml)
- [DESCRIPTION.rst](DESCRIPTION.rst)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [deepchecks/analytics/__init__.py](deepchecks/analytics/__init__.py)
- [docs/source/_static/switcher.json](docs/source/_static/switcher.json)
- [docs/source/general/usage/ci_cd.rst](docs/source/general/usage/ci_cd.rst)
- [makefile](makefile)
- [requirements/dev-nlp-requirements.txt](requirements/dev-nlp-requirements.txt)
- [requirements/dev-requirements.txt](requirements/dev-requirements.txt)
- [requirements/nlp-requirements.txt](requirements/nlp-requirements.txt)
- [setup.py](setup.py)

</details>



This page provides essential information for developers contributing to the Deepchecks project. It covers the development environment setup, build system, testing infrastructure, CI/CD pipelines, documentation procedures, and release process. For specific information about the architecture and components, see [Architecture](#2).

## Setting Up the Development Environment

Deepchecks supports Python 3.6 to 3.10 and uses a Makefile-based build system to standardize the development workflow.

### Prerequisites

- Python 3.6-3.10
- Git
- Make (for Unix-based systems) or equivalent for Windows

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/deepchecks/deepchecks
cd deepchecks

# Create virtual environment and install dependencies
make env
make requirements
make dev-requirements

# For NLP module development
make dev-nlp-requirements

# Install in development mode
make develop
```

The `make env` command creates a virtual environment and the subsequent commands install the necessary dependencies for development, including testing tools and documentation generators.

Sources: [makefile:139-153](), [makefile:178-208](), [setup.py:18-20]()

### Key Make Commands

| Command | Description |
|---------|-------------|
| `make env` | Creates a Python virtual environment |
| `make requirements` | Installs main dependencies |
| `make dev-requirements` | Installs development dependencies |
| `make test` | Runs the test suite |
| `make validate` | Runs code style checks (pylint & docstring) |
| `make docs` | Builds documentation |
| `make clean` | Cleans build artifacts |
| `make trailing-spaces` | Removes trailing whitespaces from Python files |

Sources: [makefile:85-137](), [makefile:212-229](), [makefile:232-245]()

## Development Workflow

### Contribution Process Diagram

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Set Up Environment"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Validate Code Style"]
    F --> G["Build Documentation"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["CI Checks Pass?"]
    J -->|Yes| K["Merge to Main"]
    J -->|No| D
    K --> L["Release Process"]
```

### Code Style and Validation

Deepchecks enforces code style through linting tools:

- **pylint**: For general code quality
- **pydocstyle**: For docstring validation
- **flake8**: For PEP 8 compliance

Run validation with:

```bash
make validate
```

This runs both code style checks (`pylint`) and docstring checks (`pydocstyle`).

Sources: [makefile:214-229](), [requirements/dev-requirements.txt:3-9](), [.github/workflows/lint.yml:1-68]()

## CI/CD Pipelines

Deepchecks uses GitHub Actions for continuous integration and delivery. The CI/CD system automates testing, validation, documentation building, and releases.

### CI/CD Architecture

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        A["Build Workflow"]
        B["Lint Workflow"]
        C["Documentation Workflow"]
        D["Release Workflow"]
    end
    
    E["Code Push/PR"] --> A & B & C
    F["Tag Push"] --> D
    
    A --> G["Test on Multiple Python Versions"]
    A --> H["Test on Windows"]
    A --> I["Test with Different scikit-learn Versions"]
    A --> J["Coverage Reporting"]
    
    B --> K["Code Style Checks"]
    B --> L["Docstring Checks"]
    B --> M["License Checks"]
    
    C --> N["Build Documentation"]
    C --> O["Validate Examples"]
    C --> P["Deploy Documentation"]
    
    D --> Q["Build Package"]
    D --> R["Publish to PyPI"]
    D --> S["Create GitHub Release"]
```

### Main CI Workflows

1. **Build Workflow** (`build.yml`): Runs on push to main and PRs
   - Runs tests on Python 3.8 and 3.9
   - Tests tabular module on Python 3.6
   - Tests on Windows
   - Tests with multiple scikit-learn versions
   - Reports code coverage

2. **Lint Workflow** (`lint.yml`): Checks code style
   - Runs pylint
   - Checks docstrings with pydocstyle
   - Verifies license headers

3. **Documentation Workflow** (`docs.yaml`): Builds and publishes docs
   - Builds Sphinx documentation
   - Validates examples
   - Deploys to GitHub Pages

4. **Release Workflow** (`release.yml`): Triggered on version tags
   - Builds distribution packages
   - Publishes to PyPI
   - Creates GitHub release

Sources: [.github/workflows/build.yml:11-178](), [.github/workflows/lint.yml:11-68](), [.github/workflows/docs.yaml:11-89](), [.github/workflows/release.yml:11-77]()

## Testing Infrastructure

### Test Organization

```mermaid
flowchart TD
    A["tests/"] --> B["tabular/"]
    A --> C["vision/"]
    A --> D["nlp/"]
    A --> E["base/"]
    A --> F["serialization/"]
    
    B --> G["checks/"]
    B --> H["suites/"]
    
    C --> I["checks/"]
    C --> J["gpu_tests/"]
    
    D --> K["checks/"]
    D --> L["properties/"]
    
    E --> M["checks/"]
    E --> N["context/"]
```

### Running Tests

Use the Makefile to run tests:

```bash
# Run all tests
make test

# Run specific test directory or file
make test args=tests/tabular

# Run with coverage
make coverage

# Run on Windows
make test-win

# Run tabular tests only
make test-tabular-only
```

The test infrastructure leverages pytest and includes fixtures for common test scenarios.

Sources: [makefile:232-276](), [requirements/dev-requirements.txt:11-19](), [.github/workflows/build.yml:27-40]()

## Documentation System

Deepchecks uses Sphinx for documentation, with support for API reference documentation, user guides, and examples.

### Documentation Build Process

```mermaid
sequenceDiagram
    participant Developer
    participant Makefile
    participant Sphinx
    participant GitHub
    
    Developer->>Makefile: make docs
    Makefile->>Sphinx: sphinx-build
    Sphinx->>Sphinx: Process RST Files
    Sphinx->>Sphinx: Generate API Docs
    Sphinx->>Sphinx: Build HTML
    Sphinx->>Makefile: Return HTML
    Makefile->>Developer: Show results
    
    Developer->>GitHub: Push changes
    GitHub->>GitHub Actions: Trigger docs workflow
    GitHub Actions->>Sphinx: Build docs
    Sphinx->>GitHub Pages: Deploy
```

### Building Documentation

```bash
# Build documentation
make docs

# Show documentation in browser
make show-docs

# Validate examples
make validate-examples
```

The documentation source files are in the `docs/source/` directory, with the main configuration in `docs/source/conf.py`.

Sources: [makefile:402-425](), [.github/workflows/docs.yaml:11-89](), [docs/source/_static/switcher.json:1-40]()

## Versioning and Packaging

Deepchecks follows semantic versioning. The version is stored in the `VERSION` file at the repository root.

### Release Process

```mermaid
flowchart TD
    A["Update VERSION File"] --> B["Create Git Tag"]
    B --> C["Push Tag to GitHub"]
    C --> D["GitHub Actions Release Workflow"]
    D --> E["Build Distribution"]
    E --> F["Publish to PyPI"]
    E --> G["Create GitHub Release"]
    F & G --> H["Update Documentation"]
```

### Building and Publishing Packages

```bash
# Build distribution packages
make dist

# Upload to PyPI
make upload

# Test upload to TestPyPI
make test-upload

# Full release process
make release
```

The package configuration is defined in `setup.py`, which reads dependencies from the `requirements/` directory.

Sources: [setup.py:11-170](), [VERSION:1](), [makefile:355-397](), [.github/workflows/release.yml:11-77]()

## License Compliance

Deepchecks is distributed under the GNU Affero General Public License (AGPL) version 3 or later. All contributions must comply with this license.

The license header is enforced on all source files using a license check workflow:

```bash
make license-check
```

This command verifies that all source files contain the appropriate license header.

Sources: [.licenserc_fix.yaml:1-46](), [.github/workflows/lint.yml:11-68]()

## Dependency Management

Dependencies are organized in multiple requirements files:

| File | Purpose |
|------|---------|
| `requirements/requirements.txt` | Core dependencies |
| `requirements/vision-requirements.txt` | Vision module dependencies |
| `requirements/nlp-requirements.txt` | NLP module dependencies |
| `requirements/nlp-prop-requirements.txt` | NLP properties dependencies |
| `requirements/dev-requirements.txt` | Development tools |
| `requirements/dev-nlp-requirements.txt` | NLP development tools |

The `setup.py` script reads these files to define the package requirements and extras.

Sources: [setup.py:79-117](), [requirements/dev-requirements.txt:1-57](), [requirements/nlp-requirements.txt:1-9](), [requirements/dev-nlp-requirements.txt:1-8]()

## Troubleshooting Common Issues

### Environment Setup Issues

- **Missing dependencies**: Ensure you've run both `make requirements` and `make dev-requirements`
- **Version conflicts**: Check Python version compatibility (3.6-3.10)
- **GPU support**: For vision tests with GPU, use `make vision-gpu-tests`

### Testing Issues

- **Test failures**: Make sure all dependencies are installed correctly
- **Environment detection**: Some tests may behave differently based on the environment

### Documentation Issues

- **Build errors**: Check for RST syntax errors in docstrings
- **Missing dependencies**: Ensure you've installed `doc-requirements`

---

