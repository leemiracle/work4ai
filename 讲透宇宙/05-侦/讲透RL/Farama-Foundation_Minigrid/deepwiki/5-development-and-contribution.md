<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Minigrid · page 5 Development and Contribution · fetched 2026-11-13 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [LICENSE](LICENSE)
- [docs/LICENSE](docs/LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive information for developers who want to contribute to the Minigrid project. It covers setting up the development environment, understanding the contribution workflow, testing procedures, documentation standards, and contribution guidelines. For specific information about using Minigrid environments, see [Usage Guide](#4).

## Project Setup

Getting started with Minigrid development requires setting up a proper development environment. This section covers the requirements and installation steps.

### Requirements

Minigrid has the following requirements:

- Python 3.8 or higher
- Core dependencies:
  - numpy >= 1.18.0
  - gymnasium >= 0.28.1
  - pygame >= 2.4.0
- Development dependencies:
  - pytest >= 7.0.1
  - pytest-mock >= 3.10.0
  - matplotlib >= 3.0
- Optional dependencies:
  - Wave Function Collapse (WFC): networkx, imageio >= 2.31.1

### Development Installation

To set up Minigrid for development:

```bash
# Clone the repository
git clone https://github.com/Farama-Foundation/Minigrid.git
cd Minigrid

# Install in development mode with testing dependencies
pip install -e ".[testing]"

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

Sources: [pyproject.toml:1-42]()

## Contribution Workflow

The development workflow for Minigrid follows standard open-source contribution practices. This section outlines the process from forking to merging.

### Contribution Process

**Diagram: Minigrid Contribution Workflow**

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Run Pre-commit Checks"]
    F --> G["Push Changes"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["CI Checks Pass"]
    J --> K["Merge PR"]
    
    style A stroke-width:2px
    style K stroke-width:2px
```

Sources: [.github/workflows/pre-commit.yml:1-21]()

### Pre-commit Hooks

Minigrid uses pre-commit hooks to ensure code quality before submission. These hooks run automatically before each commit when installed.

**Diagram: Pre-commit System**

```mermaid
graph LR
    A["pre-commit"] -->|"Runs"| B["Code Formatters"]
    A -->|"Runs"| C["Linters"]
    A -->|"Runs"| D["Type Checkers"]
    
    B --> B1["black"]
    B --> B2["isort"]
    
    C --> C1["flake8"]
    
    D --> D1["pyright"]
    
    style A stroke-width:2px
```

The pre-commit configuration enforces:
- Code formatting with Black
- Import sorting with isort
- Type checking with pyright

Sources: [pyproject.toml:46-83](), [.github/workflows/pre-commit.yml:1-21]()

## Testing Framework

Minigrid uses pytest for testing. This section explains how to run and write tests.

### Running Tests

To run the test suite:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_specific.py

# Run with verbose output
pytest -v
```

### Writing Tests

Tests should be placed in the `tests/` directory with filenames starting with `test_`. The project uses pytest fixtures and mocking capabilities from pytest-mock.

**Diagram: Testing Framework**

```mermaid
graph TD
    A["pytest"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    
    B --> D["test_core/"]
    B --> E["test_wrappers/"]
    
    C --> F["test_environments/"]
    
    G["pytest.ini_options"] --> A
    
    style A stroke-width:2px
```

Sources: [pyproject.toml:84-87]()

## Documentation System

Documentation is a critical part of Minigrid. This section explains how the documentation is generated and maintained.

### Documentation Structure

**Diagram: Documentation System**

```mermaid
graph TD
    A["docs/"] --> B["conf.py"]
    A --> C["index.md"]
    A --> D["environments/"]
    A --> E["api/"]
    A --> F["_scripts/"]
    
    F --> G["gen_gifs.py"]
    F --> H["gen_env_docs.py"]
    
    I["Sphinx Build"] --> J["HTML Documentation"]
    
    B --> I
    C --> I
    D --> I
    E --> I
    G --> D
    H --> D
    
    style A stroke-width:2px
    style I stroke-width:2px
```

### Building Documentation

To build the documentation locally:

```bash
# Install documentation dependencies
pip install -e ".[docs]"

# Build the documentation
cd docs
make html
```

The generated documentation will be in the `docs/_build/html/` directory.

## Code Standards

Minigrid follows specific coding standards to maintain code quality and consistency.

### Code Formatting

The project uses:
- **Black** for code formatting
- **isort** for import sorting with the following configuration:
  - Profile: black
  - Atomic mode: enabled
  - Add imports: `from __future__ import annotations`

### Type Checking

Minigrid uses pyright for type checking with a "basic" checking mode. Type annotations are encouraged for all new code.

**Diagram: Code Quality Tools**

```mermaid
graph TD
    A["Code Quality"] --> B["Formatting"]
    A --> C["Linting"]
    A --> D["Type Checking"]
    
    B --> E["black"]
    B --> F["isort"]
    
    C --> G["flake8"]
    
    D --> H["pyright"]
    
    I["pyproject.toml"] --> E
    I --> F
    I --> H
    
    style A stroke-width:2px
```

Sources: [pyproject.toml:46-83]()

## Contribution Guidelines

This section outlines the guidelines for contributing to Minigrid.

### Code of Conduct

Contributors to Minigrid are expected to follow the Farama Foundation Code of Conduct, which promotes:

- Being open to collaboration
- Focusing on community benefit
- Respecting differing viewpoints
- Showing empathy and respectfulness
- Gracefully accepting constructive criticism
- Using welcoming and inclusive language

### License

Minigrid is licensed under the MIT License. By contributing to the project, you agree to license your contributions under the same license.

**Table: Key Contribution Guidelines**

| Aspect | Guidelines |
|--------|------------|
| Code Style | Follow Black and isort formatting |
| Documentation | Update docs for new features/changes |
| Tests | Add tests for new functionality |
| Commits | Use clear, descriptive commit messages |
| Pull Requests | Link to relevant issues, describe changes |
| Code Review | Be respectful and constructive |

Sources: [CODE_OF_CONDUCT.rst:1-68](), [LICENSE:1-41]()

## Project Structure

Understanding the repository structure is essential for effective contributions.

**Diagram: Minigrid Repository Structure**

```mermaid
graph TD
    A["Minigrid Repository"] --> B["minigrid/"]
    A --> C["tests/"]
    A --> D["docs/"]
    A --> E["Configuration Files"]
    
    B --> B1["core/"]
    B --> B2["envs/"]
    B --> B3["wrappers.py"]
    B --> B4["minigrid_env.py"]
    
    B1 --> B1a["grid.py"]
    B1 --> B1b["world_object.py"]
    B1 --> B1c["mission.py"]
    
    B2 --> B2a["simple_envs.py"]
    B2 --> B2b["multiroom.py"]
    B2 --> B2c["babyai/"]
    
    E --> E1["pyproject.toml"]
    E --> E2[".pre-commit-config.yaml"]
    E --> E3["LICENSE"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style B1 stroke-width:2px
    style B2 stroke-width:2px
```

Sources: [pyproject.toml:30-44]()

By following these guidelines and understanding the project structure, you'll be well-equipped to contribute to the Minigrid project effectively.

---

