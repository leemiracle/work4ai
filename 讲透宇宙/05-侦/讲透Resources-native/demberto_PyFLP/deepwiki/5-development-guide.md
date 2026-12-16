<!-- source: DeepWiki mcp.deepwiki.com · repo demberto/PyFLP · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [MANIFEST.in](MANIFEST.in)
- [docs/contributing.rst](docs/contributing.rst)
- [tox.ini](tox.ini)

</details>



This guide provides an overview of PyFLP's development process, tooling, and contribution workflow for developers who want to contribute to the project. It covers the development environment setup, quality assurance tools, testing infrastructure, and the continuous integration pipeline that ensures code quality.

For detailed instructions on specific topics, refer to the child pages: [Environment Setup](#5.1), [Testing Strategy](#5.2), [Contributing Code](#5.3), [CI/CD Pipeline](#5.4), and [Documentation System](#5.5).

## Development Workflow Overview

PyFLP follows a standard fork-and-pull-request workflow with multiple quality gates to ensure code reliability and consistency across the codebase.

```mermaid
graph TB
    FORK["Fork Repository"]
    CLONE["Clone Locally"]
    BRANCH["Create Feature Branch"]
    DEVELOP["Develop & Test Locally"]
    COMMIT["Commit Changes"]
    PRECOMMIT["pre-commit Hooks<br/>black, ruff, pyupgrade"]
    FIX["Fix Issues"]
    PUSH["Push to Fork"]
    PR["Create Pull Request"]
    CI["CI Pipeline Runs<br/>test.yml"]
    MATRIX["Test Matrix<br/>3 OS × 6 Python versions"]
    REVIEW["Code Review"]
    MERGE["Merge to master"]
    DEPLOY["Auto-deploy on Tag<br/>publish.yml"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT -->|Fails| FIX
    FIX --> COMMIT
    PRECOMMIT -->|Passes| PUSH
    PUSH --> PR
    PR --> CI
    CI --> MATRIX
    MATRIX --> REVIEW
    REVIEW -->|Changes requested| DEVELOP
    REVIEW -->|Approved| MERGE
    MERGE --> DEPLOY
```

**Sources**: [docs/contributing.rst:1-183](), [.pre-commit-config.yaml:1-27](), [.github/workflows/test.yml:1-59](), [.github/workflows/publish.yml:1-39]()

## Repository Structure

Understanding the repository structure helps contributors navigate the codebase effectively:

| Directory/File | Purpose |
|----------------|---------|
| `pyflp/` | Main package source code (models, events, descriptors) |
| `tests/` | Test suite with pytest test cases |
| `tests/assets/` | Test assets including FL Studio presets and FLP files |
| `docs/` | Sphinx documentation source files (RST format) |
| `.github/workflows/` | GitHub Actions CI/CD workflow definitions |
| `.vscode/` | VS Code workspace settings and recommendations |
| `tox.ini` | Tox environment configuration for multi-version testing |
| `.pre-commit-config.yaml` | Pre-commit hook definitions |
| `pyproject.toml` | Project metadata and build configuration |
| `requirements.txt` | Runtime dependencies |
| `docs/requirements.txt` | Documentation build dependencies |

**Sources**: [.gitignore:1-149](), [MANIFEST.in:1-6]()

## Development Tools

PyFLP uses a comprehensive toolchain to maintain code quality:

```mermaid
graph LR
    subgraph "Code Quality"
        BLACK["black<br/>Code Formatter"]
        RUFF["ruff<br/>Fast Linter"]
        PYUPGRADE["pyupgrade<br/>Syntax Modernizer"]
        MYPY["mypy<br/>Type Checker"]
    end
    
    subgraph "Testing"
        PYTEST["pytest<br/>Test Framework"]
        COVERAGE["coverage<br/>Coverage Analysis"]
        TOX["tox<br/>Environment Manager"]
    end
    
    subgraph "Documentation"
        SPHINX["sphinx<br/>Doc Generator"]
        AUTODOC["autodoc<br/>API Reference"]
        M2R2["m2r2<br/>Markdown Support"]
    end
    
    subgraph "Version Control"
        GIT["git<br/>VCS"]
        PRECOMMIT["pre-commit<br/>Hook Manager"]
    end
    
    GIT --> PRECOMMIT
    PRECOMMIT --> BLACK
    PRECOMMIT --> RUFF
    PRECOMMIT --> PYUPGRADE
    
    TOX --> PYTEST
    TOX --> MYPY
    PYTEST --> COVERAGE
```

**Sources**: [.pre-commit-config.yaml:14-26](), [tox.ini:6-14](), [docs/contributing.rst:152-177]()

### Code Formatting and Linting

All code must pass through automated formatters and linters before being committed:

- **black**: Enforces consistent code formatting with zero configuration
- **ruff**: Fast Python linter that replaces multiple tools (flake8, isort, etc.)
- **pyupgrade**: Automatically upgrades syntax to Python 3.8+ features
- **mypy**: Static type checker for type hint validation

These tools run automatically via pre-commit hooks configured in [.pre-commit-config.yaml:1-27](). Contributors using VS Code benefit from integrated support via workspace settings in [.vscode/settings.json:1-17]().

**Sources**: [.pre-commit-config.yaml:1-27](), [.vscode/settings.json:1-17](), [docs/contributing.rst:17-19]()

### Testing Infrastructure

PyFLP's testing strategy relies on:

- **pytest**: Primary test framework for writing and executing tests
- **coverage**: Measures code coverage with branch analysis
- **tox**: Creates isolated environments for testing across multiple Python versions

The test suite uses FL Studio **preset files** (`.fst`) as test assets, allowing isolated testing of individual models. See [Testing Strategy](#5.2) for details on the preset-based testing approach.

**Sources**: [tox.ini:6-14](), [docs/contributing.rst:98-128]()

## Quality Gates

Contributors encounter multiple quality gates that ensure code meets project standards:

```mermaid
graph TB
    WRITE["Write Code"]
    LOCALTEST["Run Tests Locally<br/>pytest"]
    COMMIT["Attempt Commit"]
    PRECOMMIT_GATE["Pre-commit Gate"]
    
    subgraph "Pre-commit Checks"
        TRAILING["trailing-whitespace"]
        ENDFILE["end-of-file-fixer"]
        CHECKTOML["check-toml"]
        CHECKYAML["check-yaml"]
        LARGEFILES["check-added-large-files"]
        BLACK_RUN["black"]
        RUFF_RUN["ruff"]
        PYUPGRADE_RUN["pyupgrade --py38-plus"]
    end
    
    PUSH["Push to Remote"]
    CI_GATE["CI Gate"]
    
    subgraph "CI Checks"
        MATRIX_TEST["Test Matrix<br/>py38-py311, pypy38-39"]
        COVERAGE_REPORT["Coverage Analysis"]
        MYPY_CHECK["Type Checking"]
        DOCS_BUILD["Documentation Build"]
    end
    
    CODECOV["Upload to Codecov"]
    
    WRITE --> LOCALTEST
    LOCALTEST --> COMMIT
    COMMIT --> PRECOMMIT_GATE
    
    PRECOMMIT_GATE --> TRAILING
    PRECOMMIT_GATE --> ENDFILE
    PRECOMMIT_GATE --> CHECKTOML
    PRECOMMIT_GATE --> CHECKYAML
    PRECOMMIT_GATE --> LARGEFILES
    PRECOMMIT_GATE --> BLACK_RUN
    PRECOMMIT_GATE --> RUFF_RUN
    PRECOMMIT_GATE --> PYUPGRADE_RUN
    
    BLACK_RUN --> PUSH
    RUFF_RUN --> PUSH
    PYUPGRADE_RUN --> PUSH
    
    PUSH --> CI_GATE
    
    CI_GATE --> MATRIX_TEST
    CI_GATE --> MYPY_CHECK
    CI_GATE --> DOCS_BUILD
    
    MATRIX_TEST --> COVERAGE_REPORT
    COVERAGE_REPORT --> CODECOV
```

**Sources**: [.pre-commit-config.yaml:1-27](), [tox.ini:1-40](), [.github/workflows/test.yml:1-59]()

### Local Quality Gate: Pre-commit Hooks

The first quality gate runs on every commit via pre-commit hooks. These hooks automatically:

1. Fix trailing whitespace and ensure files end with newlines
2. Validate TOML and YAML syntax
3. Prevent commits of large files
4. Format code with `black`
5. Lint code with `ruff`
6. Upgrade syntax to Python 3.8+ with `pyupgrade --py38-plus`

Configuration: [.pre-commit-config.yaml:1-27]()

**Sources**: [.pre-commit-config.yaml:1-27](), [docs/contributing.rst:14-19]()

### CI Quality Gate: GitHub Actions

The second quality gate runs on every push and pull request via GitHub Actions workflow `test.yml`. The workflow:

1. Tests code across **3 operating systems**: macOS, Windows, Ubuntu
2. Tests code across **6 Python versions**: 3.8, 3.9, 3.10, 3.11, PyPy 3.8, PyPy 3.9
3. Runs type checking with `mypy`
4. Collects coverage data from all test runs
5. Uploads combined coverage to Codecov for analysis

Configuration: [.github/workflows/test.yml:1-59]()

The `tox.ini` configuration defines environment-specific behavior through the `[gh]` section mapping Python versions to tox environments.

**Sources**: [.github/workflows/test.yml:1-59](), [tox.ini:32-40]()

## Development Environment

Contributors can use any IDE, but PyFLP provides optimized configuration for **VS Code**. The workspace includes:

- **Recommended settings** for Python development ([.vscode/settings.json:1-17]())
- **Extension recommendations** for enhanced productivity ([.vscode/extensions.json:1-17]())
- **Task shortcuts** for common operations on Windows ([.vscode/tasks.json:1-19]())

Key VS Code features:

| Feature | Configuration |
|---------|---------------|
| Type checking | Pylance strict mode enabled |
| Formatting | black on save |
| Linting | ruff and mypy enabled |
| Testing | pytest with test discovery |
| Inlay hints | Function return types shown |
| Auto-import | Disabled (frequently wrong) |
| Import format | Relative imports preferred |

For detailed setup instructions, see [Environment Setup](#5.1).

**Sources**: [.vscode/settings.json:1-17](), [.vscode/extensions.json:1-17](), [.vscode/tasks.json:1-19](), [docs/contributing.rst:63-94]()

## Testing Approach

PyFLP employs a unique testing strategy using **FL Studio preset files** as isolated test assets. This approach allows testing individual models without requiring complete FLP project files.

### Preset-Based Test Assets

Test assets are organized in `tests/assets/`:

- **Channel presets**: Test sampler, instrument, automation, and layer channels
- **Insert presets**: Test mixer inserts and effect slots
- **Plugin presets**: Test VST and native plugin models (e.g., `plucked.fst`, `fruit-kick.fst`)
- **Common FLP files**: Test models that cannot be exported as presets (Pattern, Arrangement)

### Test Asset Limitations

The preset-based approach has a known limitation: **Insert models require version information from parent Mixer/Project**, which presets don't include. This dependency is acknowledged as a design issue that complicates testing.

Additionally, some models like **Pattern** and the entire **arrangement** module cannot be exported as presets, requiring full FLP files for testing.

For detailed testing guidelines and test structure, see [Testing Strategy](#5.2).

**Sources**: [docs/contributing.rst:98-128]()

## Pull Request Process

Contributors follow a standard GitHub flow:

1. **Fork** the repository to your GitHub account
2. **Clone** your fork locally
3. **Create a branch** for your feature/bugfix: `git checkout -b my_feature`
4. **Install dependencies**: `pip install -r requirements.txt -r docs/requirements.txt tox`
5. **Develop** your changes with local testing: `pytest`
6. **Commit** changes (pre-commit hooks run automatically)
7. **Push** to your fork: `git push origin my_feature`
8. **Create a pull request** on GitHub
9. **Wait for CI** to complete (test matrix runs)
10. **Address review feedback** if needed
11. **Merge** after approval

All pull requests must:
- Pass all pre-commit hooks
- Pass the full test matrix (18 combinations: 3 OS × 6 Python versions)
- Maintain or improve code coverage
- Include updated documentation if APIs changed

For detailed contribution guidelines and code style requirements, see [Contributing Code](#5.3).

**Sources**: [docs/contributing.rst:14-52]()

## Continuous Integration Pipeline

The CI pipeline executes on every push and pull request via two GitHub Actions workflows:

### Test Workflow (`test.yml`)

Runs comprehensive testing across environments:

```mermaid
graph TB
    TRIGGER["Push/PR to master"]
    CHECKOUT["Checkout Code"]
    SETUP["Setup Python Matrix<br/>3.8, 3.9, 3.10, 3.11<br/>pypy3.8, pypy3.9"]
    CACHE["Cache pip Dependencies"]
    INSTALL["Install tox + tox-gh"]
    TOX_RUN["Run tox"]
    
    subgraph "Tox Environments"
        PY38["py38 environment"]
        PY39["py39 environment"]
        PY310["py310 environment"]
        PY311["py311 environment<br/>+ precommit"]
        PYPY38["pypy38 environment"]
        PYPY39["pypy39 environment"]
        DOCS["docs environment<br/>py310 only"]
    end
    
    UPLOAD["Upload Coverage Artifacts"]
    COMBINE["Combine Coverage Data"]
    CODECOV["Upload to Codecov"]
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> CACHE
    CACHE --> INSTALL
    INSTALL --> TOX_RUN
    
    TOX_RUN --> PY38
    TOX_RUN --> PY39
    TOX_RUN --> PY310
    TOX_RUN --> PY311
    TOX_RUN --> PYPY38
    TOX_RUN --> PYPY39
    TOX_RUN --> DOCS
    
    PY38 --> UPLOAD
    PY39 --> UPLOAD
    PY310 --> UPLOAD
    PY311 --> UPLOAD
    PYPY38 --> UPLOAD
    PYPY39 --> UPLOAD
    
    UPLOAD --> COMBINE
    COMBINE --> CODECOV
```

The workflow runs on **3 operating systems** (macOS, Windows, Ubuntu) for each Python version, resulting in **18 total test runs** per push.

**Sources**: [.github/workflows/test.yml:1-59](), [tox.ini:1-40]()

### Publish Workflow (`publish.yml`)

Triggers on version tags (e.g., `v1.0.0`) to automate releases:

1. Build source distribution and wheel with `python -m build`
2. Validate packages with `twine check dist/*`
3. Extract changelog for the version using `changelog-reader-action`
4. Create GitHub release with artifacts and changelog
5. Publish to PyPI using `gh-action-pypi-publish`

**Sources**: [.github/workflows/publish.yml:1-39]()

For detailed CI/CD configuration and troubleshooting, see [CI/CD Pipeline](#5.4).

## Documentation System

PyFLP uses **Sphinx** for documentation generation with a custom transformation pipeline. The system handles a unique challenge: Python docstrings are written in **GitHub-flavored Markdown** (for VS Code compatibility), but Sphinx uses **reStructuredText**.

The `docs/conf.py` implements a five-stage transformation pipeline:

1. Replace version text with shields.io badge HTML
2. Extract type information from descriptor classes
3. Convert GFM tables and images to RST via `m2r2`
4. Remove erroneous `__init__` signatures from models
5. Include underscore-prefixed obsolete event IDs in documentation

Documentation builds automatically on Read the Docs for every commit to the master branch.

For detailed documentation guidelines and Sphinx configuration, see [Documentation System](#5.5).

**Sources**: [docs/contributing.rst:130-177]()

## Dependency Management

PyFLP uses **Dependabot** for automated dependency updates:

- **Schedule**: Weekly updates on Mondays
- **Scope**: Python packages in `requirements.txt` and `docs/requirements.txt`
- **Process**: Dependabot creates PRs that trigger CI pipeline
- **Assignment**: PRs auto-assigned to maintainer
- **Exception**: `m2r2` is excluded from updates

Configuration: [.github/dependabot.yml:1-16]()

**Sources**: [.github/dependabot.yml:1-16]()

## Key Development Commands

Common commands for contributors:

```bash
# Clone and setup
git clone https://github.com/demberto/PyFLP
cd PyFLP
python -m venv venv
./venv/Scripts/activate  # Windows
source venv/bin/activate  # Unix
pip install -r requirements.txt -r docs/requirements.txt tox

# Run tests locally
pytest                    # All tests
pytest tests/test_channel.py  # Specific test file
coverage run -m pytest    # With coverage
coverage report           # Show coverage report

# Run tox environments
tox                       # All environments
tox -e py310              # Specific Python version
tox -e precommit          # Pre-commit checks only
tox -e docs               # Documentation build

# Manual code quality checks
black pyflp tests         # Format code
ruff pyflp tests          # Lint code
mypy pyflp                # Type checking

# Documentation
cd docs
make html                 # Build documentation
make linkcheck            # Check for broken links
```

**Sources**: [tox.ini:1-40](), [docs/contributing.rst:53-61]()

## Next Steps

For detailed information on specific topics, proceed to the relevant child page:

- **[Environment Setup](#5.1)**: Detailed instructions for setting up development environment, configuring VS Code, and installing dependencies
- **[Testing Strategy](#5.2)**: In-depth guide to test asset creation, test structure, and the `conftest.py` helper infrastructure
- **[Contributing Code](#5.3)**: Code style guidelines, branching strategy, commit message conventions, and PR best practices
- **[CI/CD Pipeline](#5.4)**: Detailed GitHub Actions workflow configurations, tox environment specifications, and release automation
- **[Documentation System](#5.5)**: Sphinx configuration details, custom transformations, Markdown-to-RST conversion, and documentation deployment

**Sources**: [docs/contributing.rst:1-183]()

---

