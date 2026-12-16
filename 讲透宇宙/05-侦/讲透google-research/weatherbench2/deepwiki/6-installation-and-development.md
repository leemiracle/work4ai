<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 6 Installation and Development · fetched 2026-11-24 -->

# Installation and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-build.yml](.github/workflows/ci-build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/submit.md](docs/source/submit.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [weatherbench2/__init__.py](weatherbench2/__init__.py)

</details>



This document covers the installation procedures, development environment setup, testing workflows, and continuous integration pipeline for WeatherBench2. It provides developers with the essential information needed to set up a working development environment and contribute to the codebase.

For information about data formats and schema used in development, see [Data Formats and Schema](#4). For documentation about command-line tools and scripts, see [Command Line Interface](#7).

## Installation

### Basic Installation

WeatherBench2 can be installed as a Python package using pip. The package is configured through [setup.py:52-68]() with a comprehensive set of dependencies for scientific computing and distributed processing.

```bash
pip install weatherbench2
```

### Development Installation

For development work, install in editable mode with test dependencies:

```bash
git clone https://github.com/google-research/weatherbench2
cd weatherbench2
pip install -e .[tests]
```

### Installation Requirements

The following installation workflow shows the core dependencies and optional extras:

```mermaid
graph TD
    A["setup.py"] --> B["Base Requirements"]
    A --> C["Optional Extras"]
    
    B --> D["apache_beam>=2.31.0"]
    B --> E["xarray>=2024.11.0"]
    B --> F["numpy>=2.1.3"]
    B --> G["jax[cpu]"]
    B --> H["xarray-beam"]
    B --> I["zarr"]
    B --> J["pandas>=2.2.3"]
    B --> K["scipy"]
    B --> L["scikit-learn"]
    B --> M["cftime>=1.6.2"]
    
    C --> N["tests: pytest, pyink, absl-py"]
    C --> O["docs: sphinx, myst-nb"]
    C --> P["gcp: apache_beam[gcp], gcsfs"]
    C --> Q["viz: matplotlib"]
    
    R["Python >=3"] --> A
```

Sources: [setup.py:18-68]()

### Dependency Categories

| Category | Purpose | Key Packages |
|----------|---------|--------------|
| **Core Data Processing** | Array operations and data handling | `numpy`, `xarray`, `pandas`, `zarr` |
| **Distributed Computing** | Large-scale data processing | `apache_beam`, `xarray-beam` |
| **Machine Learning** | Numerical computations | `jax`, `scipy`, `scikit-learn` |
| **Time Handling** | Calendar and time operations | `cftime` |
| **Testing** | Development and testing | `pytest`, `pyink`, `absl-py` |
| **Documentation** | Sphinx documentation | `sphinx`, `myst-nb`, `myst-parser` |
| **Cloud Support** | Google Cloud Platform | `apache_beam[gcp]`, `gcsfs` |
| **Visualization** | Plotting and graphics | `matplotlib` |

Sources: [setup.py:18-51](), [setup.py:59-64]()

## Development Environment Setup

### Repository Structure

The WeatherBench2 development environment is organized around the core package and supporting infrastructure:

```mermaid
graph LR
    A["weatherbench2/"] --> B["Core Package"]
    C["scripts/"] --> D["Command Line Tools"]
    E["docs/"] --> F["Documentation"]
    G[".github/workflows/"] --> H["CI/CD Pipeline"]
    I["tests/"] --> J["Test Suites"]
    
    B --> K["__init__.py"]
    B --> L["metrics.py"]
    B --> M["evaluation.py"]
    B --> N["config.py"]
    
    D --> O["evaluate.py"]
    D --> P["slice_dataset.py"]
    D --> Q["regrid.py"]
    
    F --> R["conf.py"]
    F --> S["Sphinx Configuration"]
    
    H --> T["ci-build.yml"]
    H --> U["lint.yml"]
```

Sources: [setup.py:66](), [docs/source/conf.py:1-81](), [.github/workflows/ci-build.yml:1-51]()

### Package Configuration

The package is configured to exclude notebooks and scripts from the installed package while including all modules under `weatherbench2/`:

- **Package Discovery**: Uses `setuptools.find_packages(exclude=['notebooks', 'scripts'])`
- **Version**: Currently at `0.2.1` as defined in [setup.py:54]()
- **Python Requirement**: Python 3+ as specified in [setup.py:67]()

Sources: [setup.py:66-67](), [weatherbench2/__init__.py:17]()

## Testing Framework

### Test Execution Workflow

The testing system uses pytest and is configured to handle both core package tests and script tests separately:

```mermaid
graph TD
    A["pytest Command"] --> B["Core Package Tests"]
    A --> C["Script Tests"]
    
    B --> D["pytest weatherbench2"]
    C --> E["Individual Script Testing"]
    
    E --> F["for test in scripts/*_test.py"]
    F --> G["pytest $test"]
    
    H["Test Dependencies"] --> I["pytest"]
    H --> J["absl-py"]
    H --> K["pyink"]
    H --> L["numcodecs<0.16.0"]
    
    M[".github/workflows/ci-build.yml"] --> A
```

Sources: [.github/workflows/ci-build.yml:44-50](), [setup.py:39-45]()

### Running Tests

Execute the full test suite using the same commands as the CI pipeline:

```bash
# Install with test dependencies
pip install -e .[tests]

# Run core package tests
pytest weatherbench2

# Run script tests individually
for test in scripts/*_test.py; do pytest $test; done
```

The script tests are run separately because they define conflicting command-line flags, requiring isolated processes as noted in [.github/workflows/ci-build.yml:48-50]().

Sources: [.github/workflows/ci-build.yml:42-50]()

## Code Quality and Linting

### Linting Configuration

WeatherBench2 uses `pyink` for code formatting with specific style requirements:

```mermaid
graph LR
    A["pyproject.toml"] --> B["pyink Configuration"]
    C[".github/workflows/lint.yml"] --> D["Automated Linting"]
    
    B --> E["line-length = 80"]
    B --> F["preview = true"]
    B --> G["pyink-indentation = 2"]
    B --> H["pyink-use-majority-quotes = true"]
    
    D --> I["pyink --check --diff --color ."]
```

Sources: [pyproject.toml:1-5](), [.github/workflows/lint.yml:44-46]()

### Code Style Standards

| Setting | Value | Purpose |
|---------|-------|---------|
| **Line Length** | 80 characters | Maintain readability |
| **Indentation** | 2 spaces | Consistent formatting |
| **Quote Style** | Majority quotes | Consistent string formatting |
| **Preview Mode** | Enabled | Use latest formatting features |

Sources: [pyproject.toml:2-4]()

## Continuous Integration Pipeline

### CI/CD Workflow Architecture

The CI/CD system uses GitHub Actions with two primary workflows for comprehensive code validation:

```mermaid
graph TD
    A["GitHub Push/PR"] --> B["CI Build Workflow"]
    A --> C["Lint Workflow"]
    
    B --> D["Python 3.11 Setup"]
    C --> E["Python 3.11 Setup"]
    
    D --> F["Pip Cache"]
    E --> G["Pip Cache"]
    
    F --> H["Install weatherbench2[tests]"]
    G --> I["Install weatherbench2[tests]"]
    
    H --> J["pytest weatherbench2"]
    H --> K["Individual Script Tests"]
    
    I --> L["pyink --check --diff --color ."]
    
    M["styfle/cancel-workflow-action"] --> B
    M --> C
```

Sources: [.github/workflows/ci-build.yml:1-51](), [.github/workflows/lint.yml:1-47]()

### CI Pipeline Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Trigger Events** | Push to main, PRs to main, manual dispatch | Automated validation |
| **Python Version** | 3.11 | Consistent testing environment |
| **Workflow Cancellation** | `styfle/cancel-workflow-action@0.7.0` | Resource optimization |
| **Dependency Caching** | Pip cache based on `setup.py` hash | Faster builds |
| **Parallel Testing** | Separate processes for script tests | Handle flag conflicts |

Sources: [.github/workflows/ci-build.yml:3-25](), [.github/workflows/ci-build.yml:36-41](), [.github/workflows/ci-build.yml:48-50]()

### Build and Test Steps

The CI pipeline follows this sequence:

1. **Environment Setup**: Cancel previous runs, checkout code, setup Python 3.11
2. **Dependency Management**: Cache pip dependencies, install package with test extras
3. **Core Testing**: Run `pytest weatherbench2` for main package tests
4. **Script Testing**: Execute individual script tests to avoid flag conflicts
5. **Linting**: Validate code style with pyink

Sources: [.github/workflows/ci-build.yml:21-50](), [.github/workflows/lint.yml:21-46]()

## Documentation Development

### Documentation Configuration

The documentation system uses Sphinx with MyST Notebook support for comprehensive documentation generation:

```mermaid
graph LR
    A["docs/source/conf.py"] --> B["Sphinx Configuration"]
    C["setup.py docs extras"] --> D["Documentation Dependencies"]
    
    B --> E["sphinx.ext.autodoc"]
    B --> F["sphinx.ext.autosummary"]
    B --> G["sphinx.ext.napoleon"]
    B --> H["myst_nb"]
    
    D --> I["sphinx"]
    D --> J["sphinx_rtd_theme"]
    D --> K["myst-nb"]
    D --> L["myst-parser"]
    
    M["html_theme = sphinx_rtd_theme"] --> N["Read the Docs Theme"]
    O["autosummary_generate = True"] --> P["Automatic API Docs"]
```

Sources: [docs/source/conf.py:41-46](), [docs/source/conf.py:62](), [docs/source/conf.py:74](), [setup.py:31-38]()

### Documentation Features

- **Theme**: Read the Docs theme with custom logo
- **Extensions**: Autodoc, autosummary, Napoleon for Google-style docstrings, MyST Notebook
- **API Generation**: Automatic API documentation from docstrings
- **Notebook Support**: Jupyter notebook integration with kernel aliases

Sources: [docs/source/conf.py:62-67](), [docs/source/conf.py:74](), [docs/source/conf.py:79-80]()

---

