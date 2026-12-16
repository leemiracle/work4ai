<!-- source: DeepWiki mcp.deepwiki.com · repo networkx/networkx · page 7 Development and Infrastructure · fetched 2026-11-19 -->

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [INSTALL.rst](INSTALL.rst)
- [doc/conf.py](doc/conf.py)
- [doc/developer/about_us.rst](doc/developer/about_us.rst)
- [doc/developer/deprecations.rst](doc/developer/deprecations.rst)
- [doc/developer/new_contributor_faq.rst](doc/developer/new_contributor_faq.rst)
- [doc/developer/nxeps/nxep-0002.rst](doc/developer/nxeps/nxep-0002.rst)
- [doc/developer/nxeps/nxep-0004.rst](doc/developer/nxeps/nxep-0004.rst)
- [doc/developer/projects.rst](doc/developer/projects.rst)
- [doc/developer/release.rst](doc/developer/release.rst)
- [doc/reference/glossary.rst](doc/reference/glossary.rst)
- [doc/reference/readwrite/dot.rst](doc/reference/readwrite/dot.rst)
- [doc/reference/utils.rst](doc/reference/utils.rst)
- [doc/release/migration_guide_from_2.x_to_3.0.rst](doc/release/migration_guide_from_2.x_to_3.0.rst)
- [doc/release/release_2.3.rst](doc/release/release_2.3.rst)
- [doc/release/release_2.7.rst](doc/release/release_2.7.rst)
- [doc/release/release_3.0.rst](doc/release/release_3.0.rst)
- [networkx/conftest.py](networkx/conftest.py)
- [networkx/utils/decorators.py](networkx/utils/decorators.py)
- [networkx/utils/misc.py](networkx/utils/misc.py)
- [networkx/utils/random_sequence.py](networkx/utils/random_sequence.py)
- [networkx/utils/tests/test_decorators.py](networkx/utils/tests/test_decorators.py)
- [networkx/utils/tests/test_misc.py](networkx/utils/tests/test_misc.py)
- [networkx/utils/tests/test_random_sequence.py](networkx/utils/tests/test_random_sequence.py)
- [pyproject.toml](pyproject.toml)
- [requirements/README.md](requirements/README.md)
- [requirements/default.txt](requirements/default.txt)
- [requirements/developer.txt](requirements/developer.txt)
- [requirements/doc.txt](requirements/doc.txt)
- [requirements/extra.txt](requirements/extra.txt)
- [requirements/release.txt](requirements/release.txt)
- [requirements/test-extras.txt](requirements/test-extras.txt)
- [requirements/test.txt](requirements/test.txt)

</details>



This document provides a comprehensive overview of NetworkX's development infrastructure and processes, including the build system, testing framework, contribution guidelines, release management, and backend systems. For more specific information on subsystems, refer to [Backend System](#7.1), [Testing Framework](#7.2), [Release Process](#7.3), and [Contribution Guidelines](#7.4).

## Development Environment and Project Structure

NetworkX follows a standard Python package structure with modular organization of functionality.

### Directory Structure

```mermaid
graph TD
    subgraph "Core Structure"
        Root["networkx/"] --> Algorithms["algorithms/"]
        Root --> Classes["classes/"]
        Root --> Drawing["drawing/"]
        Root --> Generators["generators/"]
        Root --> Linalg["linalg/"]
        Root --> Readwrite["readwrite/"]
        Root --> Utils["utils/"]
        Root --> Tests["tests/"]
    end
    
    subgraph "Build & Documentation"
        ProjectRoot["Project Root"] --> Doc["doc/"]
        ProjectRoot --> Requirements["requirements/"]
        ProjectRoot --> PyProject["pyproject.toml"]
        ProjectRoot --> Contributing["CONTRIBUTING.rst"]
    end
```

Sources: [pyproject.toml](), [CONTRIBUTING.rst]()

### Setting Up a Development Environment

You can use either venv or conda to set up your development environment:

```bash
# Using venv
python -m venv networkx-dev
source networkx-dev/bin/activate
pip install -r requirements/default.txt -r requirements/test.txt -r requirements/developer.txt
pip install -e .

# Using conda
conda create --name networkx-dev
conda activate networkx-dev
conda install -c conda-forge --file requirements/default.txt --file requirements/test.txt --file requirements/developer.txt
pip install -e .
```

It's also recommended to install pre-commit hooks:

```bash
pre-commit install
```

Sources: [CONTRIBUTING.rst:39-86](), [requirements/default.txt](), [requirements/developer.txt](), [requirements/test.txt]()

## Build System

NetworkX uses setuptools as its build backend, configured in `pyproject.toml`.

### Build Configuration

```mermaid
graph TD
    subgraph "Build System Components"
        PyProject["pyproject.toml"] --> BuildSystem["Build Configuration"]
        PyProject --> Metadata["Package Metadata"]
        PyProject --> Dependencies["Dependencies"]
        PyProject --> EntryPoints["Entry Points"]
        PyProject --> ToolConfig["Tool Configuration"]
    end
    
    subgraph "Dependencies"
        OptionalDeps["Optional Dependencies"] --> Default["default"]
        OptionalDeps --> Developer["developer"]
        OptionalDeps --> Doc["doc"]
        OptionalDeps --> Example["example"]
        OptionalDeps --> Extra["extra"]
        OptionalDeps --> Test["test"]
    end
    
    BuildSystem --> PackagingTool["setuptools"]
    Dependencies --> PackagingTool
    EntryPoints --> PackagingTool
    Metadata --> PackagingTool
    PackagingTool --> Distribution["Distribution Packages"]
```

The build configuration includes:
- Package metadata (name, version, authors, description)
- Dependencies (both required and optional)
- Entry points for backend plugins
- Tool configurations (ruff, mypy, etc.)

Sources: [pyproject.toml:1-139](), [requirements/README.md]()

## Development Workflow and Contributing

The development workflow follows standard open-source practices:

```mermaid
graph TD
    subgraph "Development Workflow"
        Fork["Fork Repository"] --> Clone["Clone Locally"]
        Clone --> Setup["Set Up Environment"]
        Setup --> Branch["Create Feature Branch"]
        Branch --> Change["Make Changes"]
        Change --> Test["Run Tests"]
        Test -- "Tests Pass" --> Format["Run Pre-commit Hooks"]
        Test -- "Tests Fail" --> Change
        Format -- "Hooks Pass" --> PR["Submit Pull Request"]
        Format -- "Hooks Fail" --> Fix["Fix Issues"]
        Fix --> Format
        PR --> Review["Code Review"]
        Review -- "Changes Requested" --> Change
        Review -- "Approved" --> Merge["Merge to Main"]
    end
```

Sources: [CONTRIBUTING.rst:13-199](), [.pre-commit-config.yaml:1-59]()

### Pre-commit Hooks

NetworkX uses pre-commit hooks to enforce code quality and standards:

| Hook | Purpose |
|------|---------|
| prettier | Format HTML, Markdown, TOML, YAML files |
| pre-commit-hooks | Basic file checks and formatting |
| ruff | Python linting and formatting |
| generate_requirements.py | Generate requirements files from pyproject.toml |
| check-import-conventions | Enforce import style conventions |

Sources: [.pre-commit-config.yaml:4-59](), [CONTRIBUTING.rst:83-86]()

## Testing Infrastructure

NetworkX uses pytest for testing with comprehensive support for different testing scenarios.

```mermaid
graph TD
    subgraph "Testing Framework"
        TestFiles["Test Files"] --> PyTest["pytest"]
        Conftest["conftest.py"] --> PyTest
        Decorators["Utility Decorators"] --> PyTest
        Source["NetworkX Source"] --> PyTest
        
        PyTest --> Normal["Standard Tests"]
        PyTest --> Coverage["Coverage Reports"]
        PyTest --> DocTests["Doctests"]
        PyTest --> Backend["Backend Tests"]
    end
    
    subgraph "Backend Testing"
        BackendOption["--backend option"] --> BackendConfig["Configure Backend"]
        BackendConfig --> DispatchTest["Test Dispatch"]
        DispatchTest --> BackendImpl["Backend Implementation"]
        DispatchTest --> FallbackImpl["Fallback to NetworkX"]
    end
```

### Running Tests

```bash
# Run all tests
PYTHONPATH=. pytest networkx

# Run tests for specific module
PYTHONPATH=. pytest networkx/algorithms

# Run with coverage
PYTHONPATH=. pytest --cov=networkx networkx

# Run doctests
PYTHONPATH=. pytest --doctest-modules networkx

# Run tests with a specific backend
PYTHONPATH=. pytest --backend=<backend_name> networkx
```

The testing infrastructure includes support for:
- Test discovery and collection
- Fixtures for common testing scenarios
- Dependency handling (skipping tests that require optional dependencies)
- Backend testing with configurable fallback behavior
- Image comparison for visualization tests

Sources: [networkx/conftest.py:1-256](), [CONTRIBUTING.rst:325-384]()

## Documentation System

NetworkX uses Sphinx for documentation, with comprehensive support for API reference, examples, and guides.

```mermaid
graph TD
    subgraph "Documentation System"
        Sources["RST Source Files"] --> Sphinx["Sphinx Builder"]
        Gallery["Example Gallery"] --> Sphinx
        API["API Documentation"] --> Sphinx
        Tutorials["Tutorials"] --> Sphinx
        Config["conf.py"] --> Sphinx
        
        Sphinx --> HTML["HTML Documentation"]
        Sphinx --> PDF["PDF Documentation"]
        Sphinx --> Other["Other Formats"]
    end
    
    subgraph "Extensions"
        SphinxGallery["sphinx-gallery"]
        NumpyDoc["numpydoc"]
        MathJax["mathjax"]
        PyDataTheme["pydata-sphinx-theme"]
        MyST["myst-nb"]
    end
    
    Extensions --> Sphinx
```

### Building Documentation

```bash
cd doc
make html
```

The documentation configuration in `conf.py` includes:
- Extensions for generating API documentation, example gallery, and more
- Theme configuration
- Version information and version switcher
- Intersphinx mappings for cross-referencing external documentation

Sources: [doc/conf.py:1-301](), [requirements/doc.txt](), [CONTRIBUTING.rst:437-467]()

## Release Process

The release process is managed through a series of structured steps:

```mermaid
graph TD
    subgraph "Release Process"
        Variables["Set Release Variables"] --> Notes["Generate Release Notes"]
        Notes --> VersionFile["Update Version Switcher"]
        VersionFile --> IndexUpdate["Update release/index.rst"]
        IndexUpdate --> InitUpdate["Update __version__ in __init__.py"]
        InitUpdate --> Commit["Commit Changes"]
        Commit --> Tag["Tag Release"]
        Tag --> Push["Push to GitHub"]
        Push --> DocUpdate["Update Documentation"]
        DocUpdate --> WebUpdate["Update Website"]
        WebUpdate --> Announce["Post Announcement"]
    end
```

The release process involves:
1. Setting version variables
2. Generating release notes
3. Updating version information in files
4. Committing and tagging the release
5. Pushing to GitHub
6. Updating documentation and website
7. Announcing the release

Sources: [doc/developer/release.rst:1-92]()

## Deprecation Policy

NetworkX follows a structured deprecation policy to ensure smooth transitions during API changes.

A deprecation cycle is necessary for breaking API changes such as:
- Changing argument orders
- Adding new required arguments
- Renaming functions or classes
- Moving functions between modules
- Changing default values

For minor releases, deprecations typically span two releases (e.g., if deprecated in 2.3, removed in 2.5).
For major releases, all removals should have been deprecated in the previous release.

Sources: [doc/developer/deprecations.rst:1-56]()

## Backend System

NetworkX has an extensible backend system that allows dispatching function calls to alternative implementations.

```mermaid
graph TD
    subgraph "Backend System Architecture"
        API["NetworkX API"] --> Decorator["_dispatchable Decorator"]
        Decorator --> Dispatcher["Dispatch Mechanism"]
        
        Dispatcher -- "No Backend Available" --> NXImpl["NetworkX Implementation"]
        Dispatcher -- "Backend Available" --> BackendImpl["Backend Implementation"]
        
        EntryPoints["Python Entry Points"] --> Registry["Backend Registry"]
        Registry --> Dispatcher
        Config["Backend Configuration"] --> Dispatcher
    end
    
    subgraph "Configuration"
        Priority["Backend Priority"]
        Fallback["Fallback Behavior"]
        Testing["Testing Mode"]
    end
    
    Configuration --> Dispatcher
```

### How the Backend System Works

1. Functions that can be dispatched to backends are decorated with the `_dispatchable` decorator
2. Backends register themselves using Python entry points in the "networkx.backends" group
3. When a function is called, the dispatcher determines which implementation to use
4. If a backend implementation is available, the call is routed there
5. Otherwise, it falls back to NetworkX's implementation (if fallback is enabled)

### Configuring the Backend System

The backend system can be configured via:
- Command-line options (`--backend`, `--fallback-to-nx`)
- Environment variables (`NETWORKX_TEST_BACKEND`, `NETWORKX_FALLBACK_TO_NX`)
- Python configuration (`nx.config.backend_priority`, `nx.config.fallback_to_nx`)

Sources: [networkx/conftest.py:23-75](), [pyproject.toml:53-54]()

## Utility Functions and Decorators

NetworkX provides several utility functions and decorators that help with development:

```mermaid
graph TD
    subgraph "Common Utilities"
        Random["Random Number Utilities"] --> NPRandom["np_random_state"]
        Random --> PyRandom["py_random_state"]
        
        Decorators["Decorator Utilities"] --> NotImpl["not_implemented_for"]
        Decorators --> OpenFile["open_file"]
        Decorators --> ArgMap["argmap"]
        
        Misc["Miscellaneous Utilities"] --> Flatten["flatten"]
        Misc --> MakeList["make_list_of_ints"]
        Misc --> Pairwise["pairwise"]
    end
```

These utilities provide:
- Consistent random number handling across NumPy and Python's random
- File handling with graceful cleanup
- Decorators for restricting implementations to certain graph types
- Argument mapping and transformation utilities

Sources: [networkx/utils/decorators.py:1-686](), [networkx/utils/misc.py:1-652](), [doc/reference/utils.rst]()

## Dependencies and Requirements

NetworkX is designed to have minimal dependencies, with optional packages for enhanced functionality:

| Category | Packages | Purpose |
|----------|----------|---------|
| default | numpy, scipy, matplotlib, pandas | Core scientific computing dependencies |
| developer | pre-commit, mypy | Development tools |
| doc | sphinx, pydata-sphinx-theme, etc. | Documentation building |
| example | osmnx, momepy, contextily, etc. | Gallery examples |
| extra | lxml, pygraphviz, pydot, sympy | Optional extended functionality |
| test | pytest, pytest-cov | Testing |
| test-extras | pytest-mpl, pytest-xdist, etc. | Advanced testing |

Sources: [pyproject.toml:56-100](), [requirements/README.md]()

## Continuous Integration and Quality Assurance

NetworkX employs continuous integration for automated testing and quality assurance:

```mermaid
graph TD
    subgraph "CI/QA Process"
        PR["Pull Request"] --> CITrigger["CI Workflow Triggered"]
        CITrigger --> PythonVersions["Test Multiple Python Versions"]
        CITrigger --> Linting["Run Linters"]
        CITrigger --> DocBuild["Build Documentation"]
        
        PythonVersions --> Report["Integration Report"]
        Linting --> Report
        DocBuild --> Report
        
        Report -- "All Checks Pass" --> Ready["Ready for Review"]
        Report -- "Checks Fail" --> FixNeeded["Fixes Needed"]
    end
```

Sources: [CONTRIBUTING.rst:141-147](), [.pre-commit-config.yaml]()

---

