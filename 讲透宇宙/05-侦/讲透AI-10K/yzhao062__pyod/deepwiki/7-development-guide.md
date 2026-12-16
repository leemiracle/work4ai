<!-- source: DeepWiki mcp.deepwiki.com · repo yzhao062/pyod · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/testing-cron.yml](.github/workflows/testing-cron.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [docs/pyod.rst](docs/pyod.rst)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides essential information for developers who wish to contribute to PyOD (Python Outlier Detection). It covers setting up a development environment, understanding the project architecture, and following the development workflow. For specific details about the testing framework, see [Testing Framework](#7.1), and for contribution guidelines, see [Contributing Guidelines](#7.2).

## Development Environment Setup

### Prerequisites

To contribute to PyOD, you need:

- Python (3.8 or newer supported, up to 3.12)
- Git for version control
- pip for package management
- For macOS developers: libomp (used by some underlying dependencies)

### Setting Up Your Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/yzhao062/pyod.git
   cd pyod
   ```

2. Install dependencies:
   ```bash
   pip install -r docs/requirements.txt
   pip install pytest coverage coveralls
   ```

3. Install the package in development mode:
   ```bash
   pip install -e .
   ```

Sources: [setup.py:39-41](), [.github/workflows/testing.yml:37-43]()

## Project Structure

The PyOD codebase follows a well-organized structure:

```mermaid
graph TD
    subgraph "Repository Structure"
        pyod["pyod/"] --> models["models/"]
        pyod --> utils["utils/"]
        pyod --> test["test/"]
        pyod --> version["version.py"]
        
        root["Repository Root"] --> pyod
        root --> docs["docs/"]
        root --> examples["examples/"]
        root --> gh[".github/"]
        root --> setup["setup.py"]
        root --> manifest["MANIFEST.in"]
        root --> req["requirements.txt"]
        
        docs --> conf["conf.py"]
        docs --> docreq["requirements.txt"]
        docs --> api["API Documentation (.rst)"]
        
        gh --> workflows["workflows/"]
        workflows --> testing["testing.yml"]
        workflows --> cron["testing-cron.yml"]
    end
```

Sources: [setup.py](), [MANIFEST.in](), [docs/conf.py]()

## Development Workflow

### Code Contribution Process

The development workflow follows these key steps:

```mermaid
graph TD
    fork["Fork Repository"] --> clone["Clone Fork"]
    clone --> branch["Create Feature Branch"]
    branch --> implement["Implement Changes"]
    implement --> test["Run Tests"]
    test --> doc["Update Documentation"]
    doc --> pr["Submit Pull Request"]
    pr --> review["Code Review"]
    review --> merge["Merge to Development/Master"]
    
    test -- "If Tests Fail" --> implement
    review -- "Changes Requested" --> implement
```

Sources: [.github/workflows/testing.yml:6-14]()

### Repository Branches

PyOD maintains two primary branches:

- `master`: Stable production code
- `development`: Active development branch

Feature branches should be created from and merged back into the `development` branch.

Sources: [.github/workflows/testing.yml:8-14]()

## Testing Infrastructure

PyOD uses a comprehensive testing framework to ensure code quality:

```mermaid
graph TD
    dev["Developer"] -- "Runs Locally" --> pytest["pytest"]
    pytest --> coverage["coverage"]
    
    pr["Pull Request"] --> githubActions["GitHub Actions CI"]
    push["Push to master/development"] --> githubActions
    schedule["Scheduled Cron Job"] --> githubActions
    
    githubActions --> matrix["Test Matrix"]
    matrix --> os["Operating Systems<br>(Ubuntu, macOS, Windows)"]
    matrix --> pyVersions["Python Versions<br>(3.8, 3.9, 3.10, 3.11)"]
    
    githubActions --> testRun["Test Run"]
    testRun --> results["Test Results"]
    results --> coveralls["Coveralls<br>Coverage Reporting"]
```

### Running Tests Locally

To run tests on your local machine:

```bash
# Run all tests
pytest

# Run with coverage analysis
coverage run --source=pyod -m pytest
coverage report
```

Sources: [.github/workflows/testing.yml:45-54](), [.github/workflows/testing-cron.yml]()

## Documentation System

PyOD uses Sphinx for generating documentation:

```mermaid
graph TD
    docSource["Documentation Source<br>(.rst files)"] --> sphinx["Sphinx Builder"]
    code["Python Code + Docstrings"] --> autodoc["sphinx.ext.autodoc"]
    autodoc --> sphinx
    refs["References<br>(zreferences.bib)"] --> bibtex["sphinxcontrib.bibtex"]
    bibtex --> sphinx
    
    sphinx --> html["HTML Documentation"]
    sphinx --> master["Master Document<br>(index.rst)"]
    
    style["Theme Configuration<br>(furo)"] --> sphinx
```

### Building Documentation

To build the documentation locally:

```bash
cd docs
pip install -r requirements.txt
make html
```

This generates HTML documentation in the `docs/_build/html` directory.

Sources: [docs/conf.py:45-53](), [docs/conf.py:91]()

## Package Distribution

PyOD follows standard Python packaging practices:

1. Package metadata and version information are defined in [setup.py]() and [pyod/version.py]()
2. Distribution contents are controlled by [MANIFEST.in]()
3. The package is available on PyPI and can be installed via pip

### Package Creation

To build a distribution package:

```bash
python setup.py sdist bdist_wheel
```

Sources: [setup.py:26-58](), [MANIFEST.in](), [setup.cfg]()

## Continuous Integration

PyOD uses GitHub Actions for continuous integration:

- Tests run automatically on pull requests and pushes to main branches
- Tests run across multiple operating systems and Python versions
- Code coverage is tracked using Coveralls
- Additional scheduled runs occur regularly to ensure compatibility

The CI configuration ensures PyOD maintains compatibility across:
- Operating Systems: Ubuntu, macOS, Windows
- Python Versions: 3.8, 3.9, 3.10, 3.11

Sources: [.github/workflows/testing.yml](), [.github/workflows/testing-cron.yml:6-9]()

## Dependencies Management

PyOD manages dependencies through:

1. Core dependencies listed in `requirements.txt`
2. Documentation dependencies in `docs/requirements.txt`
3. Test dependencies specified in CI workflows

When contributing new features, make sure to update the appropriate requirements files if introducing new dependencies.

Sources: [setup.py:21-24](), [docs/conf.py]()

## API Documentation

PyOD uses a structured approach to API documentation:

- Main package documentation in [docs/pyod.rst]()
- Models and utilities documented in their respective modules
- Documentation follows NumPy/SciPy docstring conventions

When adding new features, ensure proper documentation with examples and parameter descriptions.

Sources: [docs/pyod.rst]()

---

