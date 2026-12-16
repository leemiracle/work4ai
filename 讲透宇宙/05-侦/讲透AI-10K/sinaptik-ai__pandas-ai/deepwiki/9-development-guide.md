<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [poetry.toml](poetry.toml)

</details>



This document covers the development workflow, tooling, and contribution process for PandasAI. It includes setup instructions for the development environment, code quality tools, testing procedures, and guidelines for contributing to the project.

For information about the core architecture and system components, see [Core Architecture](#3). For details about configuration management, see [Configuration Management](#6).

## Development Environment Setup

PandasAI uses Poetry for dependency management and requires specific development tooling to maintain code quality standards.

### Package Management with Poetry

The project uses Poetry as the primary package manager, configured through [poetry.toml:1-4]() to create virtual environments within the project directory.

```mermaid
graph TD
    subgraph "Development Setup"
        Poetry["poetry install --all-extras --with dev"]
        VirtualEnv["Virtual Environment<br/>.venv/"]
        DevDeps["Development Dependencies"]
    end
    
    subgraph "Project Structure"
        PyProject["pyproject.toml<br/>Dependencies & Config"]
        PoetryLock["poetry.lock<br/>Locked Versions"]
        PoetryToml["poetry.toml<br/>Virtual Env Config"]
    end
    
    Poetry --> VirtualEnv
    Poetry --> DevDeps
    PyProject --> Poetry
    PoetryLock --> Poetry
    PoetryToml --> VirtualEnv
    
    DevDeps --> Ruff["ruff (linting/formatting)"]
    DevDeps --> Pytest["pytest (testing)"]
    DevDeps --> PreCommit["pre-commit (hooks)"]
```

**Development Environment Setup Workflow**

Sources: [CONTRIBUTING.md:20-26](), [poetry.toml:1-4]()

## Code Quality and Pre-commit Hooks

The project enforces code quality through automated pre-commit hooks that run linting, formatting, and testing before each commit.

### Pre-commit Hook Configuration

The pre-commit configuration [.pre-commit-config.yaml:1-41]() defines multiple stages of code validation:

```mermaid
graph LR
    subgraph "Pre-commit Pipeline"
        Commit["git commit"]
        RuffLint["ruff --fix --select=I"]
        RuffFormat["ruff-format"]
        PoetryCheck["poetry-check"]
        PoetryLock["poetry-lock"]
        InstallDeps["make install_deps install_extension_deps"]
        PytestCheck["make test_all"]
        Sourcery["sourcery --diff=git diff HEAD"]
    end
    
    Commit --> RuffLint
    RuffLint --> RuffFormat
    RuffFormat --> PoetryCheck
    PoetryCheck --> PoetryLock
    PoetryLock --> InstallDeps
    InstallDeps --> PytestCheck
    PytestCheck --> Sourcery
    Sourcery --> Success["Commit Success"]
```

**Pre-commit Hook Execution Flow**

### Code Quality Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `ruff` | Linting and import sorting | `--fix --select=I` on `pandasai`, `examples`, `tests` |
| `ruff-format` | Code formatting | Default configuration |
| `poetry` | Dependency validation | `poetry-check` and `poetry-lock` |
| `sourcery` | Code quality analysis | `--diff=git diff HEAD --no-summary` |

### Make Commands for Development

The project provides several make targets for development tasks:

- `make format_diff` - Run ruff linting
- `make format` - Run ruff formatting  
- `make spell_fix` - Run codespell for spell checking
- `make tests` - Run pytest test suite
- `make install_deps install_extension_deps` - Install dependencies

Sources: [.pre-commit-config.yaml:1-41](), [CONTRIBUTING.md:36-60]()

## Testing Framework

PandasAI uses pytest for its testing framework with comprehensive test coverage requirements.

### Test Execution Pipeline

```mermaid
graph TD
    subgraph "Testing Workflow"
        MakeTest["make tests"]
        Pytest["pytest execution"]
        TestAll["make test_all"]
        Coverage["Coverage reporting"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        ExtensionTests["Extension Tests"]
    end
    
    subgraph "Test Artifacts"
        CoverageXML["coverage.xml"]
        CoverageReport[".coverage"]
        TestCache[".pytest_cache/"]
    end
    
    MakeTest --> Pytest
    TestAll --> Pytest
    Pytest --> UnitTests
    Pytest --> IntegrationTests  
    Pytest --> ExtensionTests
    Pytest --> Coverage
    Coverage --> CoverageXML
    Coverage --> CoverageReport
    Pytest --> TestCache
```

**Testing Framework Architecture**

The testing configuration excludes generated artifacts through [.gitignore:6,43-44]() which ignores `.pytest_cache`, `.coverage`, and `coverage.xml`.

Sources: [CONTRIBUTING.md:63-71](), [.gitignore:6,43-44](), [.pre-commit-config.yaml:25-31]()

## Contributing Workflow

The contribution process follows a structured workflow ensuring code quality and compatibility.

### Contribution Process Flow

```mermaid
graph TD
    subgraph "Contribution Workflow"
        Fork["Fork Repository"]
        Clone["Clone Fork"]
        Changes["Make Changes"]
        Tests["Add Tests"]
        PreCommit["pre-commit install"]
        Lint["Code Quality Check"]
        TestSuite["Run Test Suite"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Quality Gates"
        RuffCheck["make format_diff"]
        FormatCheck["make format"] 
        SpellCheck["make spell_fix"]
        TestCheck["make tests"]
    end
    
    subgraph "Validation Steps"
        ModifiedCode["Modified Code"]
        NewFeature["New Feature"]
        BugFix["Bug Fix"]
        TestCoverage["Test Coverage"]
    end
    
    Fork --> Clone
    Clone --> PreCommit
    PreCommit --> Changes
    Changes --> Tests
    Tests --> RuffCheck
    RuffCheck --> FormatCheck
    FormatCheck --> SpellCheck
    SpellCheck --> TestCheck
    TestCheck --> PR
    
    ModifiedCode --> TestCoverage
    NewFeature --> TestCoverage
    BugFix --> TestCoverage
```

**Complete Contribution Workflow**

### Code Quality Requirements

Before submitting a pull request, contributors must ensure:

1. **Linting compliance**: No ruff errors or warnings
2. **Format compliance**: Code formatted with ruff-format
3. **Test coverage**: All modified code includes tests
4. **Spell checking**: No spelling errors detected by codespell
5. **Dependency validation**: Poetry configuration is valid

Sources: [CONTRIBUTING.md:5-16](), [CONTRIBUTING.md:36-71]()

## Sample Datasets

The project includes sample datasets for development and testing purposes, located in the `examples/data/` directory.

### Available Sample Datasets

| Dataset | Description | Use Case |
|---------|-------------|----------|
| `heart.csv` | Heart disease dataset | Health data analysis, classification tasks |
| `loans_payments.csv` | Loan payment records | Financial data analysis, payment prediction |

### Dataset Structure

**Heart Disease Dataset** [examples/data/heart.csv:1-920]()
- **Records**: 919 patient records
- **Features**: Age, Sex, ChestPainType, RestingBP, Cholesterol, FastingBS, RestingECG, MaxHR, ExerciseAngina, Oldpeak, ST_Slope, HeartDisease
- **Use Cases**: Medical data analysis, binary classification

**Loan Payments Dataset** [examples/data/loans_payments.csv:1-502]()
- **Records**: 500 loan records  
- **Features**: Loan_ID, loan_status, Principal, terms, effective_date, due_date, paid_off_time, past_due_days, age, education, Gender
- **Status Types**: PAIDOFF, COLLECTION, COLLECTION_PAIDOFF
- **Use Cases**: Financial analysis, payment behavior prediction

These datasets are excluded from version control through [.gitignore:49-50]() but are maintained in the repository for consistent development and testing.

```mermaid
graph LR
    subgraph "Sample Data Usage"
        Examples["examples/data/"]
        HeartCSV["heart.csv<br/>Medical Dataset"]
        LoansCSV["loans_payments.csv<br/>Financial Dataset"]
        
        Testing["Development Testing"]
        Documentation["Example Scripts"]
        Tutorials["Tutorial Content"]
    end
    
    Examples --> HeartCSV
    Examples --> LoansCSV
    HeartCSV --> Testing
    HeartCSV --> Documentation
    LoansCSV --> Testing
    LoansCSV --> Tutorials
```

**Sample Dataset Integration**

Sources: [examples/data/heart.csv:1-920](), [examples/data/loans_payments.csv:1-502](), [.gitignore:49-50]()

## Release Process

The release process is currently manual and managed by developers with administrative rights to the repository. Releases typically occur when new features or bug fixes are ready for distribution.

The release workflow involves:
1. Creating a new release on GitHub
2. Publishing the new version to PyPI
3. Updating version numbers and documentation

Sources: [CONTRIBUTING.md:73-75]()