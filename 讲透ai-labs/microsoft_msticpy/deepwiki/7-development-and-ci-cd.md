<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msticpy · page 7 Development and CI/CD · fetched 2026-11-19 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azurepipelines/azure-pipelines-publish-pypi.yml](.azurepipelines/azure-pipelines-publish-pypi.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [azure-pipelines.yml](azure-pipelines.yml)
- [conda/conda-reqs-dev-pip.txt](conda/conda-reqs-dev-pip.txt)
- [conda/conda-reqs-dev.txt](conda/conda-reqs-dev.txt)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [msticpy/auth/azure_auth_core.py](msticpy/auth/azure_auth_core.py)
- [msticpy/common/utility/types.py](msticpy/common/utility/types.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [tests/auth/test_azure_auth_core.py](tests/auth/test_azure_auth_core.py)

</details>



This page documents the development workflows, Continuous Integration/Continuous Deployment (CI/CD) pipelines, and contribution guidelines for the MSTICPy project. It covers the tools, processes, and infrastructure used to maintain code quality, run automated tests, and deploy new versions of the package.

## Development Environment Setup

Setting up a development environment for MSTICPy requires installing the necessary dependencies specified in the requirements files.

```mermaid
flowchart TD
    subgraph "Development Environment Setup"
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Install Pre-commit Hooks"]
        C --> D["Configure Development Tools"]
        D --> E["Run Tests Locally"]
    end

    B --> B1["requirements-all.txt"]
    B --> B2["requirements-dev.txt"]
    B --> B3["conda/conda-reqs-dev.txt"]
    C --> C1[".pre-commit-config.yaml"]
```

Sources: [requirements-dev.txt](), [conda/conda-reqs-dev.txt](), [.pre-commit-config.yaml]()

### Development Dependencies

MSTICPy uses several development dependencies for testing, linting, and documentation:

```python
# Core testing dependencies
pytest>=5.0.1
pytest-cov>=2.11.1
pytest-xdist>=2.5.0
pytest-check>=1.0.1

# Code quality tools
black>=20.8b1, <25.0.0
flake8>=3.8.4
pylint>=2.5.3
mypy>=0.812
bandit>=1.7.0
pydocstyle>=6.0.0
ruff>=0.6.6
```

Source: [requirements-dev.txt]()

### Pre-commit Hooks

MSTICPy uses pre-commit hooks to ensure code quality before committing changes. The pre-commit configuration includes:

| Hook | Purpose |
|------|---------|
| `check-yaml`, `check-json`, `trailing-whitespace` | Basic file checks |
| `black` | Code formatting |
| `pylint` | Code analysis |
| `flake8` | Style guide enforcement |
| `isort` | Import sorting |
| `pydocstyle` | Documentation style checking |
| `ruff` | Fast Python linter |
| `check_reqs_all` | Ensure requirements files are up to date |

Source: [.pre-commit-config.yaml]()

## Code Quality and Testing

MSTICPy enforces high code quality standards through various automated tools and tests that run both locally and in CI pipelines.

```mermaid
flowchart TD
    subgraph "Code Quality Process"
        A["Developer Code Changes"] --> B["Pre-commit Hooks"]
        B --> C["Local Testing"]
        C --> D["Pull Request"]
        D --> E["CI Pipeline Tests"]
        E --> F["Code Review"]
        F --> G["Merge to Main"]
    end

    B --> B1["Formatting: black/isort"]
    B --> B2["Linting: pylint/flake8/ruff"]
    B --> B3["Type Checking: mypy"]
    B --> B4["Security: bandit"]
    
    C --> C1["Unit Tests"]
    C --> C2["Integration Tests"]
    C --> C3["Documentation Tests"]
    
    E --> E1["Multi-Python Version Tests"]
    E --> E2["OS Matrix Tests"]
    E --> E3["Security Scans"]
```

Sources: [.github/workflows/python-package.yml](), [.pre-commit-config.yaml]()

### Testing Framework

MSTICPy uses pytest as its testing framework. Tests are organized in the `tests` directory and include unit tests, integration tests, and documentation tests.

Key testing configurations:
- Tests are run against multiple Python versions (3.8, 3.9, 3.10, 3.11)
- Tests are run on multiple operating systems (Windows, macOS, Linux)
- Code coverage is tracked and reported

To run tests locally:

```bash
pytest tests -n auto --cov=msticpy --cov-report=xml
```

Sources: [.github/workflows/python-package.yml:87](), [azure-pipelines.yml:100]()

## CI/CD Pipelines

MSTICPy uses both GitHub Actions and Azure Pipelines for CI/CD. These pipelines automatically build, test, and deploy the package.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline Architecture"
        PR["Pull Request Created"] --> GH["GitHub Actions CI"]
        PR --> AZ["Azure Pipelines"]
        
        GH --> GH1["Build Job"]
        GH --> GH2["Docs Job"]
        GH --> GH3["Lint Job"]
        
        AZ --> AZ1["Python Tests"]
        AZ --> AZ2["Security Checks"]
        AZ --> AZ3["Sphinx Docs"]
        
        GH1 --> CheckStatus["Check Status Job"]
        GH2 --> CheckStatus
        GH3 --> CheckStatus
        
        AZ1 --> Package["Create Python Package"]
        AZ2 --> Package
        
        CheckStatus --> |"If main branch build fails"| Issue["Create GitHub Issue"]
        
        Package --> Deploy["PyPI Deployment"]
    end
```

Sources: [.github/workflows/python-package.yml](), [azure-pipelines.yml](), [.azurepipelines/azure-pipelines-publish-pypi.yml]()

### GitHub Actions Workflow

The GitHub Actions workflow is defined in `.github/workflows/python-package.yml` and includes:

1. **Build Job**: Runs tests on multiple Python versions
   - Sets up Python environment
   - Installs dependencies
   - Prepares test data
   - Runs pytest with coverage reporting

2. **Docs Job**: Builds documentation
   - Sets up Sphinx environment
   - Builds HTML documentation

3. **Lint Job**: Runs linting and static analysis
   - black for code formatting
   - flake8 for style checking
   - pylint for code analysis
   - mypy for type checking
   - bandit for security analysis
   - pydocstyle for documentation style
   - pyroma for package standards

4. **Check Status Job**: Creates a GitHub issue if the build fails on the main branch

The workflow is triggered on:
- Push to main branch
- Pull requests to main or release/* branches
- Schedule (runs every Sunday, Tuesday, and Thursday)

Sources: [.github/workflows/python-package.yml:6-13](), [.github/workflows/python-package.yml:15-94](), [.github/workflows/python-package.yml:96-128](), [.github/workflows/python-package.yml:129-220](), [.github/workflows/python-package.yml:221-234]()

### Azure Pipelines

Azure Pipelines are defined in `azure-pipelines.yml` and include:

1. **Python Tests Stage**: Runs tests on different operating systems
   - Windows and macOS testing
   - Installs dependencies and prepares test data
   - Runs pytest with coverage reporting

2. **Security Checks Stage**: Runs security analysis
   - CredScan for credential scanning
   - PoliCheck for policy compliance
   - Vulnerability Assessment
   - Component Governance
   - AntiMalware scanning
   - OWASP Dependency Check

3. **Create Python Package Stage**: Creates distribution package
   - Builds source distribution and wheel
   - Publishes package as artifact

Sources: [azure-pipelines.yml:36-133](), [azure-pipelines.yml:134-247](), [azure-pipelines.yml:247-271]()

### PyPI Publication Pipeline

The PyPI publication pipeline is defined in `.azurepipelines/azure-pipelines-publish-pypi.yml` and handles:
- Building the package wheel and source distribution
- Authenticating with PyPI or TestPyPI
- Uploading the package to the appropriate feed

This pipeline is manually triggered (not automatic) and can publish to either TestPyPI for testing or PyPI for official releases.

Sources: [.azurepipelines/azure-pipelines-publish-pypi.yml:3-4](), [.azurepipelines/azure-pipelines-publish-pypi.yml:42-101]()

## Documentation Build Process

MSTICPy documentation is built using Sphinx with the Read the Docs theme. The documentation source is in the `docs` directory.

```mermaid
flowchart TD
    subgraph "Documentation Build Process"
        A["Documentation Source"] --> B["Sphinx Build"]
        B --> C["HTML/PDF Output"]
        C --> D["Publication"]
        
        A --> A1["docs/source/*.rst"]
        A --> A2["docs/source/conf.py"]
        A --> A3["Package Docstrings"]
        
        B --> B1["sphinx-build"]
        B --> B2["Read the Docs Theme"]
        B --> B3["Extensions"]
        
        B3 --> B3A["autodoc"]
        B3 --> B3B["napoleon"]
        B3 --> B3C["autosectionlabel"]
    end
```

Sources: [docs/source/conf.py](), [docs/requirements.txt](), [.github/workflows/python-package.yml:96-128](), [azure-pipelines.yml:121-133]()

### Documentation Configuration

The Sphinx configuration is defined in `docs/source/conf.py`. Key configurations include:

- Theme: Read the Docs theme
- Extensions: autodoc, autosummary, napoleon, etc.
- Documentation style: NumPy style docstrings

Documentation is built during CI/CD processes and can be built locally using:

```bash
cd docs
make html
```

Sources: [docs/source/conf.py:57-67](), [docs/source/conf.py:104]()

## Release Process

```mermaid
flowchart TD
    subgraph "Release Process"
        A["Create Release Branch"] --> B["Version Bump"]
        B --> C["Update Change Log"]
        C --> D["Pull Request to main"]
        D --> E["Merge to main"]
        E --> F["Create GitHub Release"]
        F --> G["PyPI Publication"]
        
        B --> B1["Update Version in _version.py"]
        
        F --> F1["Tag Release"]
        F --> F2["Release Notes"]
        
        G --> G1["Test PyPI First"]
        G --> G2["Verify Package"]
        G --> G3["Official PyPI"]
    end
```

Sources: [.azurepipelines/azure-pipelines-publish-pypi.yml]()

The release process involves:

1. Creating a release branch (usually `release/X.Y.Z`)
2. Updating the version number in the `_version.py` file
3. Updating the change log with new features and fixes
4. Opening a pull request to merge changes to main
5. After approval and merge, creating a GitHub release with appropriate tags
6. Publishing to PyPI using the Azure Pipeline

### Version Management

Versions follow semantic versioning (MAJOR.MINOR.PATCH) and are defined in `msticpy/_version.py`.

## Contributing to MSTICPy

```mermaid
flowchart TD
    subgraph "Contribution Process"
        A["Fork Repository"] --> B["Create Feature Branch"]
        B --> C["Implement Changes"]
        C --> D["Write Tests"]
        D --> E["Verify Locally"]
        E --> F["Create Pull Request"]
        F --> G["Code Review"]
        G --> H["Address Feedback"]
        H --> I["Merge to main"]
        
        E --> E1["Run Tests"]
        E --> E2["Run Pre-commit"]
        E --> E3["Documentation Updates"]
    end
```

To contribute to MSTICPy:

1. Fork the repository
2. Create a feature branch
3. Make your changes following the coding standards
4. Add or update tests as needed
5. Run the pre-commit hooks and fix any issues
6. Create a pull request to the main branch
7. Address any feedback from code reviews

### Coding Standards

MSTICPy follows these coding standards:

- Code is formatted with Black
- Imports are sorted with isort
- Python type hints are used and checked with mypy
- Documentation follows NumPy style
- Tests are required for new features

Sources: [.pre-commit-config.yaml](), [pyproject.toml:12-23]()

## Development Tools Reference

| Tool | Purpose | Configuration |
|------|---------|--------------|
| pytest | Testing | `pytest.ini` |
| black | Code formatting | `pyproject.toml` |
| flake8 | Style checking | `.flake8` |
| pylint | Code analysis | `.pylintrc` |
| mypy | Type checking | `mypy.ini` |
| pydocstyle | Documentation checking | `pyproject.toml` |
| isort | Import sorting | `pyproject.toml` |
| pre-commit | Git hooks | `.pre-commit-config.yaml` |
| ruff | Fast linting | `pyproject.toml` |

Sources: [.pre-commit-config.yaml](), [pyproject.toml]()