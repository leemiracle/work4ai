<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · page 5 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.travis.yml](.travis.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)

</details>



This guide provides information for developers who want to contribute to or extend the easyquotation library. It covers setting up the development environment, version management, testing, and code quality tools. For usage instructions, see [Usage Guide](#4).

## Development Environment Setup

Development environment diagram:
```mermaid
flowchart LR
    CloneRepo["Clone Repository"] --> InstallDev["pipenv install --dev"]
    InstallDev --> ActivateShell["pipenv shell"]
    ActivateShell --> ReadyForDev["Ready for Development"]
```
Sources: [Pipfile:6-22]()

easyquotation uses pipenv for dependency management to create a consistent development environment. Python 3.6 is the target version for the project.

### Setting Up Your Environment

1. Install pipenv if you don't have it already
2. Clone the repository
3. Install development dependencies with `pipenv install --dev`
4. Activate the virtual environment with `pipenv shell`

Key development dependencies include:
- pytest and pytest-cov for testing
- pre-commit for git hooks
- pylint for linting
- mypy for type checking
- isort for import sorting
- black for code formatting
- bumpversion for version management

Sources: [Pipfile:11-22]()

## Development Workflow

Development workflow diagram:
```mermaid
flowchart TD
    CodeChanges["Code Changes"] --> FormatCode["Format Code"]
    CodeChanges --> SortImports["Sort Imports"]
    CodeChanges --> LintCode["Lint Code"]
    CodeChanges --> TypeCheck["Type Check"]
    FormatCode & SortImports & LintCode & TypeCheck --> PreCommit["Pre-commit Hooks"]
    PreCommit --> GitCommit["Git Commit"]
    GitCommit --> GitPush["Git Push"]
    GitPush --> TravisCI["Travis CI"]
    TravisCI --> AutomatedTests["Automated Tests"]
```
Sources: [Pipfile:27-33](), [.travis.yml:9-14]()

### Code Quality Tools

easyquotation employs several code quality tools that can be run via pipenv scripts:

| Tool | Purpose | Command |
|------|---------|---------|
| Black | Code formatting | `pipenv run format path/to/file.py` |
| isort | Import sorting | `pipenv run sort_imports path/to/file.py` |
| pylint | Code linting | `pipenv run lint path/to/file.py` |
| mypy | Type checking | `pipenv run type_check path/to/file.py` |

Note that both `format` and `sort_imports` commands automatically add files to git staging after processing.

Sources: [Pipfile:27-31]()

### Pre-commit Hooks

The pre-commit tool automatically runs code quality checks before each commit. To set it up:

```bash
pipenv run pre-commit install
```

This ensures all code meets quality standards before being committed.

Sources: [Pipfile:13]()

## Version Management

Version management workflow diagram:
```mermaid
flowchart LR
    Development["Development"] --> ReadyToRelease["Ready to Release"]
    ReadyToRelease --> BumpVersion["pipenv run bump patch|minor|major"]
    BumpVersion --> UpdateBumpversion["Update version in .bumpversion.cfg"]
    BumpVersion --> UpdateInit["Update version in __init__.py"]
    BumpVersion --> UpdateSetup["Update version in setup.py"]
    BumpVersion --> CreateTag["Create Git Tag"]
    UpdateBumpversion & UpdateInit & UpdateSetup & CreateTag --> NewVersion["New Version Released"]
```
Sources: [.bumpversion.cfg:1-7](), [Pipfile:33]()

easyquotation uses bumpversion to manage version numbers. The version information is stored in `.bumpversion.cfg` and propagated to other files.

### Bumping the Version

To bump the version:

```bash
pipenv run bump [major|minor|patch]
```

This command:
1. Updates requirements.txt based on Pipfile.lock
2. Commits the requirements.txt changes
3. Updates the version in `.bumpversion.cfg`, `easyquotation/__init__.py`, and `setup.py`
4. Creates a git commit for the version changes
5. Creates a git tag for the new version (format: `{new_version}`)

The current version is 0.7.7 as defined in [.bumpversion.cfg:2]().

Sources: [.bumpversion.cfg:1-7](), [Pipfile:33]()

## Testing

Testing workflow diagram:
```mermaid
flowchart TD
    WriteTests["Write Tests"] --> RunTest["pipenv run test"]
    RunTest --> RunPytest["Run pytest"]
    RunPytest --> CoverageReport["Generate Coverage Report"]
    RunTest --> CI["Continuous Integration"]
    CI --> TravisCI["Travis CI Tests"]
```
Sources: [Pipfile:32](), [.travis.yml:13-14]()

### Running Tests

To run the test suite with coverage reporting:

```bash
pipenv run test
```

This executes pytest with coverage for the easyquotation package.

Sources: [Pipfile:32]()

### Continuous Integration

The project uses Travis CI for continuous integration. The workflow is defined in [.travis.yml:1-14]() and includes:

1. Setting up a Python 3.6 environment
2. Installing pipenv
3. Installing all dependencies via pipenv
4. Running the test suite

Every push to the repository triggers this CI process.

Sources: [.travis.yml:1-14]()

## Extending easyquotation

Extension architecture diagram:
```mermaid
classDiagram
    BaseQuotation <|-- NewDataSource
    
    class BaseQuotation {
        <<abstract>>
        +stock_api str
        +format_response_data(rep_data, kwargs) Dict
        +real(stock_codes, prefix) Dict
        +market_snapshot(prefix) Dict
    }
    
    class NewDataSource {
        +stock_api str
        +format_response_data(rep_data, kwargs) Dict
    }
```

### Adding a New Data Source

To add a new data source to easyquotation:

1. Create a new module in the easyquotation package (e.g., `newdatasource.py`)
2. Implement a class that inherits from `BaseQuotation`
3. Override the required methods:
   - `stock_api` property: Define the API endpoint
   - `format_response_data`: Format the API response into the standard format
4. Register the new source in `easyquotation/api.py`

Example implementation:

```python
from easyquotation.basequotation import BaseQuotation

class NewDataSource(BaseQuotation):
    stock_api = "https://api.example.com/quotes"
    
    def format_response_data(self, rep_data, **kwargs):
        # Transform API response to standard format
        formatted_data = {}
        # Process rep_data...
        return formatted_data
```

After implementation, users can access the new data source using:

```python
quotation = easyquotation.use("newdatasource")
```

## Code Organization

Code organization diagram:
```mermaid
flowchart TD
    PipenvScripts["Pipenv Scripts"] --> DevelopmentTools["Development Tools"]
    DevelopmentTools --> Black["Black Formatter"]
    DevelopmentTools --> Isort["Import Sorter"]
    DevelopmentTools --> Pylint["Code Linter"]
    DevelopmentTools --> Mypy["Type Checker"]
    DevelopmentTools --> PreCommit["Pre-commit Hooks"]
    DevelopmentTools --> Bumpversion["Version Manager"]
    DevelopmentTools --> Pytest["Test Runner"]
    
    TravisCI["Travis CI"] --> CI["Continuous Integration"]
    CI --> TestExecution["Test Execution"]
    CI --> CoverageReport["Coverage Report"]
```
Sources: [Pipfile:11-22](), [Pipfile:27-33]()

### Project Structure

Key files for development:

- `.bumpversion.cfg`: Version configuration
- `Pipfile` and `Pipfile.lock`: Dependency management
- `.travis.yml`: CI configuration

### Development Commands

The project provides convenient pipenv scripts:

```bash
# Format code
pipenv run format path/to/file.py

# Sort imports
pipenv run sort_imports path/to/file.py

# Lint code
pipenv run lint path/to/file.py

# Check types
pipenv run type_check path/to/file.py

# Run tests with coverage
pipenv run test

# Bump version
pipenv run bump [major|minor|patch]
```

Sources: [Pipfile:27-33]()

These tools help maintain code quality and consistency throughout the development process.

---

