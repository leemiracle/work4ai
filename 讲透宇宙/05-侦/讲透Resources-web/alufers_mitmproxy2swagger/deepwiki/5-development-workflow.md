<!-- source: DeepWiki mcp.deepwiki.com · repo alufers/mitmproxy2swagger · page 5 Development Workflow · fetched 2026-11-16 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the development workflow for contributing to the mitmproxy2swagger project. It covers setting up the development environment, using the development tools, and understanding the continuous integration process. For information about deployment and distribution, see [Deployment and Distribution](#6).

## Development Environment Setup

Setting up a development environment for mitmproxy2swagger requires a few key steps:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Poetry"]
    B --> C["Install Dependencies"]
    C --> D["Configure Pre-commit Hooks"]
    D --> E["Ready for Development"]
```

### 1. Installing Poetry

mitmproxy2swagger uses Poetry for dependency management. Poetry provides a consistent environment and simplifies package management.

To install Poetry:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. Clone Repository and Install Dependencies

Once Poetry is installed:

```bash
git clone https://github.com/alufers/mitmproxy2swagger.git
cd mitmproxy2swagger
poetry install
```

The `poetry install` command creates a virtual environment and installs all dependencies defined in the `pyproject.toml` file, including development dependencies.

### 3. Configure Pre-commit Hooks

Pre-commit hooks ensure code quality before each commit:

```bash
poetry run pre-commit install
```

Sources: [pyproject.toml:1-56]()

## Dependency Management

mitmproxy2swagger uses Poetry to manage both runtime and development dependencies.

```mermaid
flowchart TD
    subgraph "pyproject.toml"
        A["Project Metadata"] --> B["Dependencies"]
        A --> C["Dev Dependencies"]
        A --> D["Tool Configurations"]
    end
    
    subgraph "Runtime Dependencies"
        B --> E["python ^3.10"]
        B --> F["mitmproxy ^11.0.2"]
        B --> G["ruamel.yaml >=0.17.32,<0.19.0"]
        B --> H["json-stream ^2.3.2"]
        B --> I["msgpack ^1.0.7"]
    end
    
    subgraph "Development Dependencies"
        C --> J["Code Quality Tools"]
        C --> K["Testing Tools"]
    end
    
    subgraph "Code Quality Tools"
        J --> L["black ^24.10.0"]
        J --> M["isort ^5.12.0"]
        J --> N["mypy ^1.13.0"]
        J --> O["flake8 ^7.1.1"]
        J --> P["docformatter ^1.7.1"]
        J --> Q["pre-commit ^4.0.1"]
    end
    
    subgraph "Testing Tools"
        K --> R["pytest ^8.3.3"]
        K --> S["pytest-asyncio >=0.20.3,<0.25.0"]
        K --> T["pytest-cov ^6.0.0"]
        K --> U["openapi-spec-validator >=0.5.6,<0.8.0"]
    end
```

### Common Dependency Commands

| Command | Description |
|---------|-------------|
| `poetry add <package>` | Add a new runtime dependency |
| `poetry add -D <package>` | Add a new development dependency |
| `poetry update` | Update all dependencies to their latest allowed versions |
| `poetry remove <package>` | Remove a dependency |
| `poetry show` | List all installed packages |
| `poetry shell` | Activate the virtual environment |

Sources: [pyproject.toml:9-28]()

## Code Quality Tools

mitmproxy2swagger employs several code quality tools to maintain consistent, well-formatted, and type-checked code.

```mermaid
flowchart LR
    A["Developer"] --> B["Write Code"]
    B --> C["Pre-commit Hooks"]
    
    subgraph "Pre-commit Hooks"
        C --> D["black: Formatting"]
        C --> E["isort: Import Sorting"]
        C --> F["flake8: Linting"]
        C --> G["mypy: Type Checking"]
        C --> H["docformatter: Docs Formatting"]
    end
    
    D --> I["Formatted Code"]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["Commit"]
```

### Tool Configurations

mitmproxy2swagger has specific configurations for each code quality tool defined in the `pyproject.toml` file:

#### Black Configuration

```
[tool.black]
line-length = 88
target-version = ['py310']
```

#### isort Configuration

```
[tool.isort]
profile = "black"
```

#### mypy Configuration

```
[tool.mypy]
python_version = "3.10"
```

#### docformatter Configuration

```
[tool.docformatter]
recursive = true
wrap-summaries = 88
```

### Running Code Quality Tools Manually

While pre-commit runs these tools automatically, you can also run them manually:

| Tool | Command | Purpose |
|------|---------|---------|
| black | `poetry run black .` | Format code |
| isort | `poetry run isort .` | Sort imports |
| flake8 | `poetry run flake8` | Check for code quality issues |
| mypy | `poetry run mypy .` | Type checking |
| docformatter | `poetry run docformatter .` | Format docstrings |

Sources: [pyproject.toml:37-53]()

## Testing Framework

mitmproxy2swagger uses pytest as its testing framework with additional plugins for asyncio support and code coverage reporting.

```mermaid
flowchart TD
    A["pytest"] --> B["Test Discovery"]
    A --> C["Test Execution"]
    A --> D["Test Reporting"]
    
    subgraph "Plugins"
        E["pytest-asyncio"] --> A
        F["pytest-cov"] --> A
    end
    
    B --> G["Tests in tests/ Directory"]
    C --> H["Test Result"]
    D --> I["Coverage Report"]
    
    J["Developer"] --> K["Run Tests"]
    K --> A
    
    L["CI Pipeline"] --> M["Run Tests with Coverage"]
    M --> A
```

### Running Tests

To run all tests:

```bash
poetry run pytest
```

To run tests with coverage:

```bash
poetry run pytest --cov
```

### pytest Configuration

pytest configuration is defined in the `pyproject.toml` file:

```
[tool.pytest.ini_options]
asyncio_default_fixture_loop_scope = "function"
```

Sources: [pyproject.toml:54-55](), [.github/workflows/python.yml:35-37]()

## Continuous Integration

mitmproxy2swagger uses GitHub Actions for continuous integration. The CI pipeline automatically runs tests and linting for every push to the master branch and for all pull requests.

```mermaid
flowchart TD
    A["Developer"] --> B["Push to GitHub"]
    B --> C["GitHub Actions Workflow"]
    
    subgraph "GitHub Actions Workflow"
        C --> D["Setup Python 3.12"]
        D --> E["Install Poetry"]
        E --> F["Install Dependencies"]
        F --> G["Run Tests with Coverage"]
        G --> H["Upload Coverage to Codecov"]
    end
    
    G --> I["Tests Pass?"]
    I -->|Yes| J["Ready for Review/Merge"]
    I -->|No| K["Fix Issues"]
    K --> A
```

The workflow is defined in `.github/workflows/python.yml`. Key steps include:

1. Setting up Python 3.12
2. Installing Poetry
3. Installing project dependencies
4. Running tests with coverage reporting
5. Uploading coverage reports to Codecov

Sources: [.github/workflows/python.yml:1-40]()

## Development Best Practices

When contributing to mitmproxy2swagger, follow these best practices:

1. **Branch Strategy**:
   - Create a feature branch from master
   - Make your changes
   - Create a pull request back to master

2. **Commit Messages**:
   - Use clear, descriptive commit messages
   - Follow conventional commit format when possible

3. **Documentation**:
   - Add docstrings to new functions and classes
   - Update documentation for major changes

4. **Testing**:
   - Add tests for new features
   - Ensure existing tests pass
   - Aim for good test coverage

5. **Code Style**:
   - Let the pre-commit hooks ensure code quality
   - Follow existing patterns in the codebase

```mermaid
flowchart LR
    A["Start New Feature"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Tests"]
    D -->|Fail| C
    D -->|Pass| E["Run Pre-commit"]
    E -->|Fail| C
    E -->|Pass| F["Create Pull Request"]
    F --> G["CI Checks"]
    G -->|Fail| C
    G -->|Pass| H["Code Review"]
    H -->|Changes Requested| C
    H -->|Approved| I["Merge to Master"]
```

Sources: [pyproject.toml:1-56](), [.github/workflows/python.yml:1-40]()

## Summary of Development Tools

Here's a summary of the key development tools used in mitmproxy2swagger:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Poetry | Dependency management | pyproject.toml |
| Black | Code formatting | line-length=88, target=py310 |
| isort | Import sorting | profile=black |
| mypy | Type checking | python_version=3.10 |
| flake8 | Code linting | - |
| docformatter | Documentation formatting | recursive=true, wrap=88 |
| pre-commit | Git hooks | - |
| pytest | Testing | asyncio_default_fixture_loop_scope=function |
| GitHub Actions | Continuous Integration | .github/workflows/python.yml |

Sources: [pyproject.toml:1-56](), [.github/workflows/python.yml:1-40]()

---

