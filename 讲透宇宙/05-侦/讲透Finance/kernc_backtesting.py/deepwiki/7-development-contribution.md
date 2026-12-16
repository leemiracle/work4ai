<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 7 Development & Contribution · fetched 2026-11-12 -->

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/README.md](doc/README.md)
- [doc/build.sh](doc/build.sh)
- [doc/pdoc_template/config.mako](doc/pdoc_template/config.mako)

</details>



This page provides an overview for developers who want to contribute to or extend the `backtesting.py` project. It covers the development environment setup, repository structure, and contribution workflow.

For detailed information on specific development topics:
- [Testing Framework](#7.1) — Comprehensive documentation of the test suite structure, test fixtures, and testing utilities.
- [Documentation System](#7.2) — Explain how documentation is generated using `pdoc3`, `jupytext`, and the build pipeline.
- [CI/CD Pipeline](#7.3) — Document GitHub Actions workflows for continuous integration, testing, and documentation deployment.
- [Contributing Guidelines](#7.4) — Explain the contribution process, issue templates, and development workflow.
- [Code Coverage & Quality](#7.5) — Document linting, type checking, code coverage tools, and quality assurance practices.

## Development Environment Setup

To contribute to `backtesting.py`, fork the repository, clone it locally, and install development dependencies. The project uses `pip` with specific extras for different development activities.

### Development Installation Steps

| Step | Command | Purpose |
|------|---------|---------|
| 1. Fork | GitHub UI | Create your fork of `kernc/backtesting.py` |
| 2. Clone | `git clone git@github.com:YOUR_USERNAME/backtesting.py` | Clone your fork locally |
| 3. Navigate | `cd backtesting.py` | Enter project directory |
| 4. Install | `pip install -e '.[doc,test,dev]'` | Install in editable mode with all development extras |

The `-e` flag enables editable mode, allowing code modifications to take effect immediately without reinstallation [CONTRIBUTING.md:43-50]().

Sources: [CONTRIBUTING.md:43-50]()

## Repository Structure

The repository follows a standard Python package structure with clear separation between core logic, testing, and documentation infrastructure.

### Repository File Organization

```mermaid
graph TB
    Root["backtesting.py repository"]
    
    Root --> MainPackage["backtesting/ (source)"]
    Root --> GitHub[".github/ (CI/CD)"]
    Root --> Doc["doc/ (documentation)"]
    
    MainPackage --> Core["backtesting.py"]
    MainPackage --> TestDir["test/"]
    
    GitHub --> Workflows["workflows/"]
    Workflows --> CI["ci.yml"]
    Workflows --> DeployDocs["deploy-docs.yml"]
    
    Doc --> BuildScript["build.sh"]
    Doc --> Examples["examples/"]
    Doc --> Templates["pdoc_template/"]
    
    TestDir --> TestRunner["__main__.py"]
    
    subgraph "Core Entities"
    Core --> BacktestClass["Backtest"]
    Core --> StrategyClass["Strategy"]
    end
```

Sources: [.github/workflows/ci.yml:1-80](), [doc/build.sh:1-116](), [CONTRIBUTING.md:55-62]()

## Contribution Workflow

The project follows standard open-source contribution practices. Contributors are encouraged to provide a Minimal Working Example (MWE) when reporting bugs [CONTRIBUTING.md:10-14]().

### Complete Contribution Flow

```mermaid
flowchart TD
    Start["Identify Issue/Feature"] --> Fork["Fork & Branch"]
    Fork --> Code["Implement Changes"]
    Code --> LocalTest["Run python -m backtesting.test"]
    LocalTest --> Lint["Run flake8 & mypy"]
    Lint --> PR["Submit Pull Request"]
    
    PR --> GHActions["GitHub Actions CI"]
    GHActions --> LintJob["Job: lint"]
    GHActions --> TestJob["Job: build / coverage"]
    GHActions --> DocJob["Job: docs"]
    
    LintJob --> AllPass{All Pass?}
    TestJob --> AllPass
    DocJob --> AllPass
    
    AllPass -->|No| Fix["Fix & Push"]
    Fix --> GHActions
    AllPass -->|Yes| Review["Maintainer Review"]
    Review --> Merge["Merged to master"]
```

Sources: [.github/workflows/ci.yml:10-65](), [CONTRIBUTING.md:55-67]()

## Testing Infrastructure

The test suite is built using Python's standard testing utilities and is executed via the module interface. Developers must ensure all tests pass before submitting a Pull Request [CONTRIBUTING.md:59-62]().

| Tool | Command | Purpose |
|------|---------|---------|
| **Test Runner** | `python -m backtesting.test` | Executes the full test suite [.github/workflows/ci.yml:52]() |
| **Coverage** | `coverage run -m backtesting.test` | Measures code execution coverage [.github/workflows/ci.yml:30]() |

For details, see [Testing Framework](#7.1).

Sources: [CONTRIBUTING.md:55-62](), [.github/workflows/ci.yml:19-32]()

## Documentation Pipeline

Documentation is generated from pdoc-compatible markdown docstrings in the code and Jupyter Notebook examples [CONTRIBUTING.md:69-74]().

### Documentation Build Architecture

```mermaid
graph LR
    Source["Python Source<br/>(Docstrings)"] --> Pdoc["pdoc3"]
    Notebooks["Example .ipynb / .py"] --> Jupytext["jupytext"]
    Jupytext --> NBConvert["jupyter-nbconvert"]
    
    Pdoc --> HTML["HTML API Ref"]
    NBConvert --> HTML_Ex["HTML Examples"]
    
    HTML --> BuildDir["doc/build/"]
    HTML_Ex --> BuildDir
    
    BuildDir --> Deploy["GitHub Pages"]
```

The build process is orchestrated by `doc/build.sh`, which also performs broken link checking [doc/build.sh:67-108]().

For details, see [Documentation System](#7.2).

Sources: [doc/build.sh:1-39](), [CONTRIBUTING.md:69-74]()

## CI/CD Automation

The project utilizes GitHub Actions to automate quality control. The primary workflow `ci.yml` runs on every push and pull request to the `master` branch [.github/workflows/ci.yml:2-5]().

- **Linting**: Uses `flake8` and `mypy` for static analysis [.github/workflows/ci.yml:15-17]().
- **Matrix Testing**: Tests across multiple Python versions (3.12, 3.13) and OS platforms (Ubuntu, Windows) [.github/workflows/ci.yml:39, 70]().
- **Deployment**: Documentation is automatically deployed via `deploy-docs.yml` when a version tag is pushed [.github/workflows/deploy-docs.yml:2-4]().

For details, see [CI/CD Pipeline](#7.3).

Sources: [.github/workflows/ci.yml:1-80](), [.github/workflows/deploy-docs.yml:1-37]()

## Quality Assurance

Code quality is enforced through strict linting and type checking.

- **Style**: `flake8` is used to ensure idiomatic code style [CONTRIBUTING.md:63-65]().
- **Types**: `mypy` is used for static type verification [CONTRIBUTING.md:66-67]().
- **Coverage**: Coverage reports are generated and combined during CI to monitor test depth [.github/workflows/ci.yml:31]().

For details, see [Code Coverage & Quality](#7.5).

Sources: [CONTRIBUTING.md:63-67](), [.github/workflows/ci.yml:19-32]()

---

