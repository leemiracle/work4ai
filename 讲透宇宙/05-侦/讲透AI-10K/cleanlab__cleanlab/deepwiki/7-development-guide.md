<!-- source: DeepWiki mcp.deepwiki.com · repo cleanlab/cleanlab · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [docs/README.md](docs/README.md)
- [docs/source/_static/.gitkeep](docs/source/_static/.gitkeep)
- [docs/source/tutorials/.gitignore](docs/source/tutorials/.gitignore)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the cleanlab library. It covers setting up a development environment, workflow practices, testing, documentation, and the release process. For users looking to integrate cleanlab into their projects, please refer to the Overview page instead.

## Setting Up a Development Environment

### Virtual Environment Setup

While not required, we recommend using a virtual environment for development:

```bash
python3 -m venv ./ENV  # create a new virtual environment
source ./ENV/bin/activate  # activate the environment
```

You only need to create the virtual environment once, but you will need to activate it every time you start a new shell.

### Installing Dependencies

1. Clone the repository and navigate to the root directory

2. Install development requirements:
```bash
pip install -r requirements-dev.txt
```

3. Install cleanlab as an editable package:
```bash
pip install -e .
```

For Apple Silicon Macs: Replace `tensorflow` in requirements-dev.txt with: `tensorflow-macos==2.9.2` and `tensorflow-metal==0.5.1`

### Handling Optional Dependencies

Cleanlab uses a modular dependency approach. Optional dependencies are grouped in the `setup.py` file:

```python
DATALAB_REQUIRE = [
    "datasets>=2.7.0",
]

IMAGE_REQUIRE = DATALAB_REQUIRE + ["cleanvision>=0.3.6"]

EXTRAS_REQUIRE = {
    "datalab": DATALAB_REQUIRE,
    "image": IMAGE_REQUIRE,
    "all": ["matplotlib>=3.5.1"],
}
```

To install cleanlab with optional dependencies:
```bash
pip install -e ".[datalab]"  # Install with datalab dependencies
pip install -e ".[image]"    # Install with image dependencies
pip install -e ".[all]"      # Install all optional dependencies
```

When designing classes that rely on optional dependencies, use lazy importing to avoid forcing users to install dependencies they don't need.

Sources: [DEVELOPMENT.md:5-40](), [setup.py:24-37]()

## Development Workflow

```mermaid
flowchart TD
    subgraph "Initial Setup"
        Clone["Clone Repository"] --> VirtualEnv["Create Virtual Environment"]
        VirtualEnv --> InstallDev["Install Dev Requirements"]
        InstallDev --> InstallEditable["Install Cleanlab Editable"]
        InstallEditable --> PreCommit["Install Pre-commit Hooks"]
    end

    subgraph "Development Cycle"
        CreateBranch["Create Feature Branch"] --> WriteCode["Write Code"]
        WriteCode --> RunTests["Run Local Tests"]
        RunTests --> FixIssues["Fix Issues"]
        FixIssues --> TypeCheck["Run Type Checking"]
        TypeCheck --> FormatCode["Format Code"]
        FormatCode --> Commit["Commit Changes"]
        Commit --> Push["Push to GitHub"]
        Push --> CreatePR["Create Pull Request"]
        CreatePR --> CIChecks["CI Checks Run"]
        CIChecks --> PRReview["Pull Request Review"]
        PRReview --> MergePR["Merge to Master"]
    end

    InstallEditable --> CreateBranch
```

Sources: [DEVELOPMENT.md:196-224](), [.github/workflows/ci.yml:1-100]()

### Code Style

Cleanlab follows the [Black](https://black.readthedocs.io/) code style. Your code will be automatically formatted if you install pre-commit hooks:

```bash
pre-commit install
```

Code style guidelines:
- Line length: maximum 100 characters
- No wildcard imports (i.e., `from module import *`)
- Follow PEP-8 coding style
- EditorConfig is used for consistent editor settings

### Pre-commit Hooks

The pre-commit framework automatically checks code style when you make a commit. Hooks include:
- Black formatting
- Import sorting
- Trailing whitespace removal
- End-of-file fixing

Sources: [DEVELOPMENT.md:196-224]()

## Testing Framework

```mermaid
flowchart LR
    subgraph "Testing System"
        direction TB
        UnitTests["Unit Tests"] --> IntegrationTests["Integration Tests"]
        IntegrationTests --> CrossPlatformTests["Cross-Platform Tests"]
    end

    subgraph "Test Commands"
        direction TB
        RunAll["pytest"] --> RunSpecific["pytest -k <filter>"]
        RunSpecific --> RunVerbose["pytest --verbose"]
        RunVerbose --> RunCoverage["pytest --cov=cleanlab/"]
    end

    subgraph "CI Testing Matrix"
        direction TB
        OS["Operating Systems
        - Ubuntu
        - macOS
        - Windows"] --> PythonVersions["Python Versions
        - 3.8
        - 3.9
        - 3.10
        - 3.11"]
        PythonVersions --> Dependencies["Dependency Checks
        - With extras
        - Without extras
        - Min versions"]
    end

    TestData["Test Data
    (from assets repo)"] --> UnitTests
```

### Running Tests

Before running tests, download the test data:
```bash
git clone https://github.com/cleanlab/assets.git
mv assets/cleanlab_test_data ./tests/datalab/data
```

Common test commands:
```bash
pytest                                      # Run all tests
pytest -k <filename or filter expression>   # Run specific tests
pytest --verbose                            # Run with verbose output
pytest --cov=cleanlab/ --cov-config .coveragerc --cov-report=html  # Run with coverage
```

### Continuous Integration

The CI system automatically runs tests on multiple operating systems and Python versions when you create a pull request. It tests:
- All supported Python versions (3.8-3.11)
- All major operating systems (Linux, macOS, Windows)
- Both with and without optional dependencies
- Minimum compatible versions of dependencies

### Type Checking

Cleanlab uses mypy for type checking:
```bash
mypy --install-types --non-interactive cleanlab
```

Sources: [DEVELOPMENT.md:125-177](), [.github/workflows/ci.yml:8-100]()

## Documentation System

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        DocStrings["Docstrings
        - NumPy Style
        - Function/Class Documentation"] --> SourceFiles["Source Files"]
        TutorialNotebooks["Tutorial Notebooks
        - Jupyter Notebooks
        - In docs/source/tutorials/"] --> DocFiles["Documentation Files"]
        RST["RST Files
        - API References
        - Guides"] --> DocFiles
    end

    subgraph "Build Process"
        sphinx["sphinx-build
        (Local Testing)"] --> sphinxMulti["sphinx-multiversion
        (Version-Specific Docs)"]
        sphinxMulti --> GHPages["GitHub Pages Workflow"]
    end

    DocFiles --> sphinx
    SourceFiles --> sphinx
    sphinx --> LocalDocs["Local Documentation"]
    GHPages --> PublishedDocs["Published Documentation
    docs.cleanlab.ai"]
```

### Documentation Style

Cleanlab uses [NumPy style](https://numpydoc.readthedocs.io/en/latest/format.html#docstring-standard) docstrings. Key guidelines:

- **Referring to cleanlab**: Use "cleanlab" without special formatting
- **Cross-referencing**: Use proper cross-references for functions/classes/methods
- **Variable names**: Use backticks for variable names: `` `pred_probs` ``
- **Math**: Use `:math:` directive for inline math or `.. math::` for blocks
- **Shapes**: Specify array shapes in the description, not in the type
- **Optional arguments**: Indicate with `, optional` in the type

### Building Documentation Locally

1. Install documentation requirements:
```bash
pip install -r docs/requirements.txt
```

2. Install Pandoc and wget

3. Build the docs:
```bash
sphinx-build docs/source cleanlab-docs
```

For full multi-version documentation:
```bash
sphinx-multiversion docs/source cleanlab-docs -D smv_branch_whitelist=YOUR_BRANCH_NAME -D smv_tag_whitelist=None
```

4. View the docs by opening `cleanlab-docs/index.html` in your browser

### Adding Documentation for New Modules

When adding a new module, follow this checklist:
1. Add docstrings and purpose description at the top of the file
2. Import the module in main `__init__.py`
3. Create detailed unit tests
4. Add the module to docs index pages
5. Create a QuickStart notebook
6. Create an examples notebook

Sources: [DEVELOPMENT.md:225-334](), [docs/README.md:23-213]()

## Adding New Modules

When adding new functionality to cleanlab in a separate module, follow this comprehensive checklist:

```mermaid
flowchart TD
    Docs["Add Module Documentation
    - Module purpose comment
    - Function docstrings"] --> Import["Import Module in __init__.py"]
    Import --> Tests["Create Unit Tests
    (tests/test_module.py)"]
    Tests --> DocsIndex["Add to Docs Index Pages
    (docs/source/index.rst)"]
    DocsIndex --> CreateRST["Create .rst File in
    docs/source/cleanlab/"]
    CreateRST --> QuickStart["Create QuickStart Tutorial
    (docs/source/tutorials)"]
    QuickStart --> Examples["Create Examples Notebook
    (in examples repo)"]
```

For contributing new issue types to Datalab, refer to the [Creating Your Own Issues Manager](https://docs.cleanlab.ai/master/cleanlab/datalab/guide/custom_issue_manager.html) guide.

Sources: [DEVELOPMENT.md:225-247]()

## Continuous Integration Pipeline

Cleanlab uses GitHub Actions for continuous integration. The main CI workflow runs:

- Tests on multiple OS and Python version combinations
- Compatibility tests with minimum dependency versions
- Type checking with mypy
- Code formatting checks with Black
- Import style checks with flake8
- Notebook linting

```mermaid
flowchart TD
    Push["Push to Repository"] --> |"Triggers"| GHActions["GitHub Actions"]
    
    subgraph "CI Pipeline"
        direction TB
        TestMatrix["Test Matrix
        - All OS
        - All Python Versions"] --> NoExtras["Test Without Extras
        and Min Dependencies"]
        NoExtras --> TypeCheck["Type Checking
        (mypy)"]
        TypeCheck --> Formatting["Code Formatting
        (Black)"]
        Formatting --> Flake8["Import Checks
        (flake8)"]
        Flake8 --> NBLint["Notebook Linting"]
    end
    
    GHActions --> CI["CI Pipeline"]
    CI --> |"Success/Failure"| Status["Status Report"]
```

Sources: [.github/workflows/ci.yml:1-109]()

## Release Process

The release process is automated using GitHub Actions. When a release is published on GitHub, the following workflows are triggered:

1. Documentation is built and deployed to docs.cleanlab.ai
2. A new release is created on PyPI with the same version number

```mermaid
flowchart TD
    VersionBump["1. Bump Version in
    cleanlab/version.py"] --> CreateRelease["2. Create GitHub Release
    with tag vX.Y.Z"]
    CreateRelease --> |"Triggers"| ReleaseWorkflow["Release Workflow"]
    
    subgraph "Automated Release Process"
        direction TB
        BuildDist["Build Distribution"] --> TestPyPI["Upload to Test PyPI"]
        TestPyPI --> TestInstall["Test Installation"]
        TestInstall --> PyPI["Upload to PyPI"]
        
        BuildDocs["Build Documentation"] --> DeployDocs["Deploy to docs.cleanlab.ai"]
    end
    
    ReleaseWorkflow --> BuildDist
    ReleaseWorkflow --> BuildDocs
```

### Version Numbering

Version numbers are stored in `cleanlab/version.py` and follow semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Incompatible API changes
- MINOR: Backward-compatible functionality
- PATCH: Backward-compatible bug fixes

### Creating a Release

1. Create a PR to bump the version in `cleanlab/version.py`
2. After merging, create a new release on GitHub:
   - Tag version should match the version in `cleanlab/version.py` (e.g., v2.6.1)
   - Target the master branch
   - Add release notes
3. Publishing the release will trigger the automated release workflow

Sources: [DEVELOPMENT.md:335-414]()

## Links

- For detailed information on documentation style and guidelines, see [Documentation System](#7.3)
- For information on the testing framework and how to run tests, see [Testing Framework](#7.2)
- For detailed release process information, see [Release Process](#7.4)

---

