<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 9 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorial/results.rst](docs/source/tutorial/results.rst)
- [docs/source/tutorial/training.rst](docs/source/tutorial/training.rst)
- [setup.py](setup.py)

</details>



This document provides guidance for developers and contributors working on the CogDL codebase. It covers development environment setup, project organization, build processes, code quality standards, and contribution workflows.

For detailed information about the codebase organization and directory structure, see [Project Structure](#9.1). For testing frameworks and continuous integration details, see [Testing and CI](#9.2).

## Development Environment Setup

CogDL uses a standard Python package structure with setuptools for package management and distribution. The development environment requires specific versions of PyTorch and related libraries for graph neural network operations.

### Core Dependencies

The package dependencies are managed through [setup.py:74-94]() and include:

| Category | Dependencies |
|----------|-------------|
| **Core ML** | `torch`, `numpy>=1.21`, `scipy`, `scikit_learn` |
| **Graph Libraries** | `networkx`, `ogb` |
| **Optimization** | `optuna==2.4.0`, `numba`, `ninja` |
| **NLP/Text** | `transformers`, `sentencepiece`, `gensim>=4.0` |
| **Development** | `pre-commit`, `flake8`, `pytest` |
| **Visualization** | `matplotlib`, `grave`, `tabulate`, `tqdm` |

### Installation Process

The package installation process is defined in [setup.py:32-95]() with the following key configurations:

```mermaid
graph TD
    SETUP["setup.py"] --> VERSION["find_version()"]
    SETUP --> DEPS["install_requires"]
    SETUP --> EXTRAS["extra_require"]
    
    VERSION --> INIT["cogdl/__init__.py"]
    DEPS --> CORE["Core Dependencies"]
    DEPS --> ML["ML Dependencies"] 
    DEPS --> DEV["Development Tools"]
    
    EXTRAS --> TEST["test: pytest"]
    
    CORE --> TORCH["torch"]
    CORE --> NUMPY["numpy>=1.21"]
    CORE --> NETWORKX["networkx"]
    
    ML --> OPTUNA["optuna==2.4.0"]
    ML --> OGB["ogb"]
    ML --> TRANSFORMERS["transformers"]
    
    DEV --> PRECOMMIT["pre-commit"]
    DEV --> FLAKE8["flake8"]
```

**Package Structure and Metadata**
- Package name: `cogdl` [setup.py:33]()
- Version: Extracted from `cogdl/__init__.py` using regex [setup.py:15-25]()
- License: MIT [setup.py:39]()
- Python support: 3.6-3.10 [setup.py:55-59]()
- Development status: Alpha [setup.py:45]()

Sources: [setup.py:1-123]()

## Documentation System

CogDL uses Sphinx for documentation generation with several extensions for enhanced functionality. The documentation system supports both reStructuredText and Markdown formats.

### Documentation Configuration

The Sphinx configuration is managed in [docs/source/conf.py:1-252]() with the following key components:

```mermaid
graph TD
    CONF["conf.py"] --> EXTENSIONS["Extensions"]
    CONF --> THEME["HTML Theme"]
    CONF --> GALLERY["Sphinx Gallery"]
    
    EXTENSIONS --> AUTODOC["sphinx.ext.autodoc"]
    EXTENSIONS --> NAPOLEON["sphinx.ext.napoleon"]
    EXTENSIONS --> MARKDOWN["recommonmark"]
    EXTENSIONS --> TABLES["sphinx_markdown_tables"]
    
    THEME --> RTD["sphinx_rtd_theme"]
    
    GALLERY --> EXAMPLES["examples/"]
    GALLERY --> TUTORIAL["tutorial_cn/examples/"]
    
    AUTODOC --> AUTOSUMMARY["autosummary_generate = True"]
    
    MARKDOWN --> RST["source_suffix = ['.rst', '.md']"]
```

**Key Documentation Features:**
- **Auto-documentation**: Generates API docs from docstrings [docs/source/conf.py:76,101]()
- **Sphinx Gallery**: Automatic example generation [docs/source/conf.py:92-98]()
- **Multi-language**: Supports both English and Chinese tutorials [docs/source/conf.py:93-94]()
- **Multiple formats**: Accepts both `.rst` and `.md` source files [docs/source/conf.py:112]()

### Documentation Dependencies

Documentation-specific dependencies are managed separately in [docs/requirements.txt:1-28]():

- **Sphinx ecosystem**: `sphinx==4.2.0`, `sphinx_rtd_theme==1.0.0`
- **Markdown support**: `markdown==3.3.4`, `recommonmark==0.7.1`
- **Extensions**: `sphinx_gallery==0.10.0`, `sphinx-markdown-tables==0.0.15`
- **PyTorch specific**: CPU-only PyTorch and PyTorch Geometric wheels for documentation builds

Sources: [docs/source/conf.py:1-252](), [docs/requirements.txt:1-28]()

## Code Quality and Standards

CogDL enforces code quality through automated formatting and linting tools integrated into the development workflow.

### Code Quality Tools

```mermaid
graph LR
    COMMIT["Git Commit"] --> PRECOMMIT["pre-commit hooks"]
    PRECOMMIT --> BLACK["black cogdl"]
    PRECOMMIT --> FLAKE8["flake8 cogdl"]
    
    BLACK --> FORMAT["Code Formatting"]
    FLAKE8 --> LINT["Code Linting"]
    
    FORMAT --> PASS["Quality Check Pass"]
    LINT --> PASS
    
    PASS --> ALLOW["Allow Commit"]
```

**Code Formatting**: Uses `black` for consistent Python code formatting [.travis.yml:19]()
**Code Linting**: Uses `flake8` for code quality checks [.travis.yml:20]()
**Pre-commit Integration**: Configured through `pre-commit` package [setup.py:88]()

### Version Control Configuration

The project uses Git with comprehensive ignore rules defined in [.gitignore:1-120]():

| Category | Ignored Items |
|----------|---------------|
| **Python** | `__pycache__/`, `*.py[cod]`, `*.egg-info/` |
| **Build** | `build/`, `dist/`, `wheels/` |
| **Documentation** | `docs/_build/`, `docs/source/_build/` |
| **Data** | `data/`, `*.npy`, `*.pt`, `*.npz` |
| **Development** | `.vscode/`, `checkpoints/`, `saved/` |

Sources: [.travis.yml:18-21](), [setup.py:88-89](), [.gitignore:1-120]()

## Continuous Integration Pipeline

CogDL uses Travis CI for automated testing and validation. The CI pipeline ensures code quality, runs tests, and builds documentation for every commit.

### CI/CD Workflow

```mermaid
graph TD
    PUSH["Git Push"] --> TRAVIS["Travis CI"]
    
    TRAVIS --> INSTALL["Installation Phase"]
    INSTALL --> PYTORCH["Install PyTorch CPU"]
    INSTALL --> PYGEOM["Install PyTorch Geometric"]
    INSTALL --> METIS["Install METIS Library"] 
    INSTALL --> DEPS["Install Dependencies"]
    INSTALL --> PACKAGE["Install CogDL Package"]
    
    PACKAGE --> QUALITY["Code Quality Checks"]
    QUALITY --> BLACK_CHECK["black cogdl"]
    QUALITY --> FLAKE8_CHECK["flake8 cogdl"]
    
    QUALITY --> TESTING["Testing Phase"]
    TESTING --> COVERAGE["coverage run --source=cogdl -m pytest tests"]
    
    TESTING --> DOCS["Documentation Build"]
    DOCS --> SPHINX["cd docs && make clean && make html"]
    
    COVERAGE --> COVERALLS["coveralls"]
```

**CI Configuration Details:**
- **Python Version**: 3.7 [.travis.yml:4]()
- **PyTorch Version**: CPU-only 1.7.1 [.travis.yml:7]()
- **PyTorch Geometric**: 2.0.7 with CPU support [.travis.yml:8-9]()
- **External Dependencies**: METIS library installation [.travis.yml:12-14]()
- **Coverage Reporting**: Integration with Coveralls [.travis.yml:28]()

### Build Environment Setup

The CI environment requires specific system-level dependencies:

1. **METIS Installation**: Graph partitioning library [.travis.yml:12-13]()
2. **GCC Configuration**: Compiler setup [.travis.yml:13]()
3. **Environment Variables**: `METIS_DLL` path configuration [.travis.yml:23]()

Sources: [.travis.yml:1-32]()

## Contributing Workflow

The development workflow integrates all the above systems to ensure consistent code quality and functionality.

### Development Process Flow

```mermaid
graph TD
    DEV["Developer"] --> CLONE["git clone repository"]
    CLONE --> SETUP_ENV["Setup Development Environment"]
    
    SETUP_ENV --> INSTALL_DEPS["pip install -r docs/requirements.txt"]
    INSTALL_DEPS --> INSTALL_PKG["pip install -e ."]
    
    INSTALL_PKG --> CODE["Write Code"]
    CODE --> LOCAL_TEST["Local Testing"]
    
    LOCAL_TEST --> BLACK_LOCAL["black cogdl/"]
    LOCAL_TEST --> FLAKE8_LOCAL["flake8 cogdl/"]
    LOCAL_TEST --> PYTEST_LOCAL["pytest tests/"]
    
    PYTEST_LOCAL --> COMMIT["git commit"]
    COMMIT --> PUSH["git push"]
    
    PUSH --> CI_PIPELINE["Travis CI Pipeline"]
    CI_PIPELINE --> CI_PASS{"CI Pass?"}
    
    CI_PASS -->|Yes| MERGE["Ready for Merge"]
    CI_PASS -->|No| FIX["Fix Issues"]
    FIX --> CODE
```

**Development Environment Commands:**
```bash
# Install development dependencies
pip install -r docs/requirements.txt
pip install -e .

# Code quality checks
black cogdl/
flake8 cogdl/

# Run tests with coverage
coverage run --source=cogdl -m pytest tests/

# Build documentation
cd docs && make clean && make html
```

Sources: [.travis.yml:15-16](), [.travis.yml:19-20](), [.travis.yml:24](), [.travis.yml:25]()

---

