<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audioseal · page 5 Development and Contributing · fetched 2026-12-09 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [src/audioseal/py.typed](src/audioseal/py.typed)

</details>



This document provides a comprehensive guide for developers who want to contribute to the AudioSeal project. It covers development environment setup, code quality standards, testing procedures, and the contribution workflow. This page serves as the entry point for development-related information.

For specific setup instructions, see [Development Environment Setup](#5.1). For detailed testing procedures, see [Testing Framework](#5.2). For automated workflows and quality assurance, see [CI/CD and Quality Assurance](#5.3).

## Development Workflow Overview

AudioSeal follows a standard GitHub-based contribution workflow with automated quality assurance and comprehensive testing. The project emphasizes code quality through multiple automated tools and maintains compatibility across multiple Python versions.

### Development Tools and Configuration

The project uses a modern Python development stack configured through `pyproject.toml`. The core development dependencies include code formatting, linting, type checking, and testing tools.

```mermaid
graph TD
    DEV["Developer Environment"] --> TOOLS["Development Tools"]
    
    TOOLS --> BLACK["black<br/>Code Formatter"]
    TOOLS --> ISORT["isort<br/>Import Sorter"] 
    TOOLS --> FLAKE8["flake8<br/>Style Linter"]
    TOOLS --> MYPY["mypy<br/>Type Checker"]
    TOOLS --> PYTEST["pytest<br/>Test Runner"]
    TOOLS --> PRECOMMIT["pre-commit<br/>Git Hooks"]
    
    BLACK --> PYPROJECT["pyproject.toml<br/>[tool.black]"]
    ISORT --> PYPROJECT_ISORT["pyproject.toml<br/>[tool.isort]"]
    FLAKE8 --> PYPROJECT_FLAKE8["pyproject.toml<br/>[tool.flake8]"]
    MYPY --> PYPROJECT_MYPY["pyproject.toml<br/>[tool.mypy]"]
    PYTEST --> PYPROJECT_PYTEST["pyproject.toml<br/>[tool.pytest.ini_options]"]
    
    PYPROJECT --> CONFIG["Unified Configuration"]
    PYPROJECT_ISORT --> CONFIG
    PYPROJECT_FLAKE8 --> CONFIG
    PYPROJECT_MYPY --> CONFIG
    PYPROJECT_PYTEST --> CONFIG
    
    CONFIG --> QUALITY["Code Quality Assurance"]
```

**Development Tool Configuration Flow**

Sources: [pyproject.toml:32-41](), [pyproject.toml:46-84]()

### Core Dependencies and Requirements

The project maintains minimal core dependencies while providing comprehensive development tooling. The core runtime dependencies are kept lightweight to ensure broad compatibility.

| Dependency Category | Components | Purpose |
|-------------------|------------|---------|
| **Core Runtime** | `torch>=1.13.0`, `numpy`, `omegaconf`, `julius` | Essential functionality |
| **Development** | `black`, `isort`, `flake8`, `mypy`, `pre-commit`, `pytest` | Code quality and testing |
| **Optional Dev** | `func_argparse`, `torchaudio`, `soundfile` | Extended functionality |

The project supports Python 3.8+ and maintains compatibility with PyTorch 1.13.0 and later versions. Type checking is enabled through the `py.typed` marker file.

Sources: [pyproject.toml:9](), [pyproject.toml:20-25](), [pyproject.toml:32-41](), [src/audioseal/py.typed:1]()

## Contribution Process

The contribution workflow follows GitHub best practices with specific requirements for code quality and testing. Contributors must complete a Contributor License Agreement (CLA) before their pull requests can be accepted.

```mermaid
flowchart TD
    FORK["Fork Repository"] --> BRANCH["Create Feature Branch"]
    BRANCH --> DEVELOP["Implement Changes"]
    
    DEVELOP --> PRECOMMIT["pre-commit Hooks"]
    PRECOMMIT --> BLACK_CHECK["black --check"]
    PRECOMMIT --> ISORT_CHECK["isort --check"]
    PRECOMMIT --> MYPY_CHECK["mypy src/"]
    
    BLACK_CHECK --> TESTS["Run Tests"]
    ISORT_CHECK --> TESTS
    MYPY_CHECK --> TESTS
    
    TESTS --> PYTEST_RUN["pytest tests/"]
    PYTEST_RUN --> PR["Create Pull Request"]
    
    PR --> PR_TEMPLATE["Fill PR Template<br/>(.github/pull_request_template.md)"]
    PR_TEMPLATE --> CLA["Complete CLA"]
    CLA --> REVIEW["Code Review"]
    
    REVIEW --> CI["GitHub Actions CI"]
    CI --> MERGE["Merge to main"]
```

**Contribution Workflow with Quality Gates**

### Pull Request Requirements

Every pull request must include specific information following the established template:

- **Why**: Justification for the feature or change
- **How**: Technical implementation details
- **Test plan**: Comprehensive testing approach with reproducible commands

Contributors must ensure their code passes all automated checks including linting, type checking, and the complete test suite.

Sources: [CONTRIBUTING.md:40-50](), [.github/pull_request_template.md:1-13]()

## Code Quality Standards

AudioSeal enforces strict code quality standards through automated tools configured in `pyproject.toml`. The configuration balances strict quality requirements with practical development needs.

### Linting and Formatting Configuration

```mermaid
graph LR
    SOURCE["Source Code"] --> TOOLS["Quality Tools"]
    
    subgraph TOOLS["Quality Assurance Tools"]
        BLACK_TOOL["black<br/>Line Length: Default<br/>Profile: black"]
        ISORT_TOOL["isort<br/>Profile: black<br/>Import Sorting"]
        FLAKE8_TOOL["flake8<br/>Ignore: E, Y<br/>Per-file ignores"]
        MYPY_TOOL["mypy<br/>Python 3.8<br/>Lenient Config"]
    end
    
    SOURCE --> BLACK_TOOL
    SOURCE --> ISORT_TOOL
    SOURCE --> FLAKE8_TOOL
    SOURCE --> MYPY_TOOL
    
    BLACK_TOOL --> FORMATTED["Formatted Code"]
    ISORT_TOOL --> SORTED["Sorted Imports"]
    FLAKE8_TOOL --> LINTED["Style Compliant"]
    MYPY_TOOL --> TYPED["Type Checked"]
```

**Code Quality Tool Pipeline**

The project uses coordinated configurations to ensure consistency:

- **Black**: Automatic code formatting with default settings
- **isort**: Import sorting with black profile for consistency  
- **flake8**: Style linting with specific ignores for black compatibility
- **mypy**: Type checking with lenient settings for practical development

Sources: [pyproject.toml:46-68]()

### Type Checking Configuration

The project includes comprehensive type checking configuration while maintaining developer productivity. The `mypy` configuration is designed to catch important type issues without being overly restrictive:

```python
# Key mypy settings from pyproject.toml
disable_error_code = "type-abstract,typeddict-unknown-key"
disallow_untyped_calls = false
ignore_missing_imports = true
python_version = 3.8
exclude = ["src/audiocraft", "examples"]
```

The presence of `py.typed` indicates the package supports type checking for users of the library.

Sources: [pyproject.toml:55-67](), [src/audioseal/py.typed:1]()

## Testing Configuration

The project uses `pytest` with comprehensive configuration for reliable testing across different environments. The testing setup includes specific filters for common warnings and exclusions for example code.

### Test Execution Environment

| Configuration | Value | Purpose |
|--------------|--------|---------|
| **Minimum pytest** | 7.1 | Modern pytest features |
| **Test paths** | `tests/` | Centralized test location |
| **Exclusions** | `examples/*` | Skip example notebooks |
| **Warning filters** | Multiple deprecation ignores | Clean test output |

The test configuration handles common deprecation warnings from dependencies while maintaining strict testing standards for the core codebase.

Sources: [pyproject.toml:69-84]()

## Legal and Community Standards

AudioSeal operates under the MIT License and follows Meta's open source community standards. All contributors must:

1. **Complete the CLA**: Required for all Meta open source projects
2. **Follow the Code of Conduct**: Inclusive and respectful community participation  
3. **Adhere to licensing**: All contributions licensed under MIT

The project maintains active issue tracking on GitHub and encourages clear, reproducible bug reports with sufficient detail for investigation.

Sources: [CONTRIBUTING.md:51-56](), [LICENSE:1-22](), [CODE_OF_CONDUCT.md:1-80]()

---

