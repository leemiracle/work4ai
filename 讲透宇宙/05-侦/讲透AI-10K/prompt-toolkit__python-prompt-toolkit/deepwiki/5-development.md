<!-- source: DeepWiki mcp.deepwiki.com · repo prompt-toolkit/python-prompt-toolkit · page 5 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [AUTHORS.rst](AUTHORS.rst)
- [examples/prompts/multiline-autosuggest.py](examples/prompts/multiline-autosuggest.py)
- [pyproject.toml](pyproject.toml)
- [tox.ini](tox.ini)

</details>



This page provides resources and guidance for developers who want to contribute to or extend the Python Prompt Toolkit library. It covers setting up a development environment, understanding the testing and quality assurance processes, and working with the codebase.

For specific information about testing and debugging prompt_toolkit applications, see [Testing and Debugging](#5.1). For guidance on extending prompt_toolkit's functionality with custom components, see [Extending prompt_toolkit](#5.2).

## Development Environment Setup

To set up a development environment for prompt_toolkit:

1. Fork and clone the repository
2. Install development dependencies (the project uses the `uv` tool for package management in CI)
3. Install the package in development mode

The project supports Python 3.8 through 3.13 as indicated in the CI configuration:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Setup Environment"]
    B --> C["Install Dependencies"]
    C --> D["Run Tests"]
    D --> E["Make Changes"]
    E --> F["Run Quality Checks"]
    F --> G["Submit PR"]
    
    subgraph "Key Commands"
        H["uvx ruff check ."]
        I["uvx ruff format ."]
        J["uvx typos ."]
        K["pytest tests/"]
        L["mypy --strict src/"]
    end
    
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
```

Title: Development Setup and Workflow

Sources: `.github/workflows/test.yaml`, `pyproject.toml`

## Code Quality and Testing Framework

The project uses a comprehensive set of tools to ensure code quality:

```mermaid
flowchart LR
    subgraph "CI_Pipeline"
        A["GitHub Actions\ntest.yaml"] --> B["Code Formatting"]
        A --> C["Type Checking"]
        A --> D["Unit Testing"]
        A --> E["Coverage Reporting"]
    end
    
    subgraph "Quality_Tools"
        B --> F["ruff check\nruff format"]
        C --> G["mypy --strict"]
        D --> H["pytest tests/"]
        E --> I["codecov"]
    end
    
    subgraph "Testing_Matrix"
        J["Python Versions:\n3.8, 3.9, 3.10,\n3.11, 3.12, 3.13"]
        K["Platforms:\nwin32, linux, darwin"]
    end
    
    H --> J
    G --> K
```

Title: Testing and Quality Assurance Infrastructure

Sources: `.github/workflows/test.yaml:12-53`

### Linting and Formatting

The project uses `ruff` for linting and code formatting, with configuration in `pyproject.toml`. Key linting rules include:

- E, W: pycodestyle errors and warnings
- F: pyflakes
- C: flake8-comprehensions
- T: print statement checks
- I: isort
- UP: pyupgrade

Certain files have specific exceptions, for example, allowing print statements in examples and debugging code.

Sources: `.github/workflows/test.yaml:24-28`, `pyproject.toml:28-64`

### Type Checking

prompt_toolkit uses `mypy` with `--strict` mode enabled, ensuring comprehensive type safety across the entire codebase:

| Setting | Value |
|---------|-------|
| check_untyped_defs | true |
| disallow_any_generics | true |
| disallow_incomplete_defs | true |
| disallow_untyped_calls | true |
| disallow_untyped_defs | true |
| strict_optional | true |
| strict_equality | true |

Type checking is performed on multiple platforms (Windows, Linux, macOS) to catch platform-specific issues.

Sources: `.github/workflows/test.yaml:36-40`, `pyproject.toml:98-115`

### Unit Testing

Tests are run using `pytest` with coverage reporting via `codecov`. The test suite is executed against all supported Python versions to ensure compatibility:

```mermaid
graph TD
    A["test.yaml CI Workflow"] --> B["Test Matrix"]
    B --> C["Python 3.8"]
    B --> D["Python 3.9"]
    B --> E["Python 3.10"]
    B --> F["Python 3.11"]
    B --> G["Python 3.12"]
    B --> H["Python 3.13"]
    
    C & D & E & F & G & H --> I["uvx --with . --with pytest coverage run -m pytest tests/"]
    I --> J["codecov Report"]
```

Title: Test Execution Across Python Versions

Sources: `.github/workflows/test.yaml:12-53`, `tox.ini:6-14`

## Code Architecture and Organization

The prompt_toolkit codebase follows a modular architecture that makes it easier to understand and contribute to specific components:

```mermaid
graph TD
    A["prompt_toolkit"] --> B["application (Application)"]
    B --> B1["run.py: run_application()"]
    
    A --> C["buffer (Buffer)"]
    C --> C1["buffer.py: Buffer class"]
    
    A --> D["completion (Completer)"]
    D --> D1["base.py: Completer interface"]
    
    A --> E["filters (Filter)"]
    E --> E1["base.py: Filter class"]
    
    A --> F["key_binding (KeyBindings)"]
    F --> F1["key_bindings.py: KeyBindings class"]
    
    A --> G["layout (Layout)"]
    G --> G1["containers.py: Container class"]
    G --> G2["controls.py: UIControl class"]
    
    A --> H["styles (Style)"]
    H --> H1["style.py: Style class"]
    
    A --> I["shortcuts (PromptSession)"]
    I --> I1["prompt.py: PromptSession class"]
    
    A --> J["validation (Validator)"]
    J --> J1["base.py: Validator interface"]
```

Title: Code Organization by Module

Sources: High-level component architecture diagrams provided

## Development Workflow and Best Practices

### Contribution Process

1. **First Contribution**: Start with small fixes or additions to get familiar with the codebase
2. **Create a Feature Branch**: Make changes in a dedicated branch
3. **Run Quality Checks**: Ensure code passes all formatting, type, and unit tests
4. **Submit Pull Request**: Include clear description of changes and their purpose

### Testing Best Practices

1. **Write Unit Tests**: Add tests for all new functionality
2. **Test Edge Cases**: Consider terminal size constraints, key combinations, etc.
3. **Type Annotations**: Maintain strict type safety with comprehensive annotations
4. **Run Full Test Suite**: Ensure changes don't break existing functionality

### Extending Components

The example `multiline-autosuggest.py` demonstrates how to extend prompt_toolkit's core functionality by creating custom components:

```mermaid
graph TD
    A["Custom Component Development"] --> B["Identify Interface to Implement"]
    B --> C["Create Custom Class"]
    C --> D["Override Required Methods"]
    D --> E["Register Component with Application"]
    
    subgraph "Example: Custom AutoSuggest"
        F["Define FakeLLMAutoSuggest class"]
        G["Implement get_suggestion() method"]
        H["Create custom Processor"]
        I["Register with PromptSession"]
    end
    
    C --> F
    D --> G
    D --> H
    E --> I
```

Title: Custom Component Development Pattern

Sources: `examples/prompts/multiline-autosuggest.py:46-65`, `examples/prompts/multiline-autosuggest.py:68-109`

## Project Management

The project is maintained by Jonathan Slenders (original creator) along with numerous contributors. Development follows an open source model with community contributions.

### Supported Python Versions

prompt_toolkit supports Python 3.8 and newer, as specified in `pyproject.toml`:

| Python Version | Status |
|----------------|--------|
| 3.8            | Supported |
| 3.9            | Supported |
| 3.10           | Supported |
| 3.11           | Supported |
| 3.12           | Supported |
| 3.13           | Supported |
| PyPy3          | Supported |

Sources: `.github/workflows/test.yaml:17`, `pyproject.toml:12-18`, `tox.ini:7`

### Dependencies

prompt_toolkit has minimal dependencies, with `wcwidth` being the only required package. This keeps the library lightweight and portable.

Sources: `pyproject.toml:24-26`

## Documentation Practices

When developing for prompt_toolkit, follow these documentation practices:

1. **Code Comments**: Explain complex algorithms and design decisions
2. **Type Hints**: Use comprehensive type hints for all public APIs
3. **Examples**: Include examples demonstrating new features
4. **README Updates**: Document significant changes in the README

Documentation is validated in CI to ensure it renders correctly on PyPI.

Sources: `.github/workflows/test.yaml:41-46`

By following these development guidelines, you can contribute effectively to the prompt_toolkit project and extend its functionality for your own applications.

---

