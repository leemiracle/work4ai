<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 11 Development and Testing · fetched 2026-11-26 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.ruff.toml](.ruff.toml)
- [uv.lock](uv.lock)

</details>



This document covers the development workflow, code quality tools, and testing procedures for the llama-models repository. It provides guidance for contributors on setting up their development environment, understanding the automated quality checks, and running tests.

For information about packaging and distribution processes, see [Packaging and Distribution](#12). For details about installation and setup from a user perspective, see [Installation and Setup](#1.1).

## Development Workflow Overview

The llama-models repository follows a structured development workflow that emphasizes code quality, consistency, and reliability through automated tooling and standardized processes.

```mermaid
graph TD
    subgraph "Developer Environment"
        DEV["Developer"]
        LOCAL["Local Changes"]
        COMMIT["git commit"]
    end
    
    subgraph "Pre-commit Pipeline"
        PRECOMMIT["pre-commit hooks"]
        RUFF["ruff check & format"]
        LICENSE["License Header Check"]
        MERGE["Merge Conflict Check"]
        LARGE["Large File Check"]
        UVEXPORT["uv-export"]
    end
    
    subgraph "Quality Gates"
        LINT["Linting Pass"]
        FORMAT["Formatting Pass"]
        HEADERS["Header Validation"]
        DEPS["Dependency Export"]
    end
    
    DEV --> LOCAL
    LOCAL --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> RUFF
    PRECOMMIT --> LICENSE
    PRECOMMIT --> MERGE
    PRECOMMIT --> LARGE
    PRECOMMIT --> UVEXPORT
    
    RUFF --> LINT
    RUFF --> FORMAT
    LICENSE --> HEADERS
    UVEXPORT --> DEPS
    
    LINT --> SUCCESS["Commit Success"]
    FORMAT --> SUCCESS
    HEADERS --> SUCCESS
    DEPS --> SUCCESS
```

**Development Workflow Architecture**

The development process is built around automated quality gates that run before each commit. Pre-commit hooks ensure code quality and consistency without requiring manual intervention from developers.

Sources: [.pre-commit-config.yaml:1-91]()

## Code Quality Tools

### Pre-commit Configuration

The repository uses a comprehensive pre-commit configuration that enforces multiple quality standards:

```mermaid
graph LR
    subgraph "Pre-commit Repositories"
        PREHOOKS["pre-commit-hooks"]
        LUCAS["Lucas-C/pre-commit-hooks"]
        RUFFPRE["astral-sh/ruff-pre-commit"]
        BLACKDOCS["adamchainz/blacken-docs"]
        UVPRE["astral-sh/uv-pre-commit"]
    end
    
    subgraph "Quality Checks"
        MERGECHECK["check-merge-conflict"]
        LARGECHECK["check-added-large-files"]
        ENDFILE["end-of-file-fixer"]
        LICENSEINS["insert-license"]
        RUFFCHECK["ruff"]
        RUFFFORMAT["ruff-format"]
        BLACKENDOCS["blacken-docs"]
        UVEXP["uv-export"]
    end
    
    PREHOOKS --> MERGECHECK
    PREHOOKS --> LARGECHECK
    PREHOOKS --> ENDFILE
    LUCAS --> LICENSEINS
    RUFFPRE --> RUFFCHECK
    RUFFPRE --> RUFFFORMAT
    BLACKDOCS --> BLACKENDOCS
    UVPRE --> UVEXP
```

**Pre-commit Tool Integration**

Key quality checks include:
- **Merge conflict detection**: Prevents commits with unresolved conflicts
- **Large file prevention**: Blocks files larger than 1MB from being committed
- **License header enforcement**: Automatically inserts copyright headers in `.py` and `.sh` files
- **Code formatting**: Uses `ruff` for both linting and formatting
- **Documentation formatting**: Applies `black` formatting to code blocks in documentation
- **Dependency synchronization**: Exports dependencies using `uv`

Sources: [.pre-commit-config.yaml:6-50]()

### Ruff Configuration

The project uses Ruff as its primary linting and formatting tool with a custom configuration:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Line Length | 120 | Maximum line length for code formatting |
| Selected Rules | B, C, E, F, N, W, B9 | Enabled linting rule categories |
| Ignored Rules | E203, E501, C408, etc. | Disabled rules for project-specific needs |

The configuration balances strict code quality with practical development needs, particularly for PyTorch conventions like `import torch.nn.functional as F`.

Sources: [.ruff.toml:1-38]()

### Disabled Quality Tools

Several additional quality tools are configured but currently disabled:

```mermaid
graph TD
    subgraph "Disabled Tools"
        MYPY["mypy - Type Checking"]
        PYDOCLINT["pydoclint - Docstring Linting"]
        LINKCHECK["markdown-link-check"]
        NOBRANCH["no-commit-to-branch"]
    end
    
    subgraph "Reasons for Disabling"
        TEMP["Temporarily disabled"]
        CONFIG["Configuration needed"]
        PERF["Performance impact"]
    end
    
    MYPY --> TEMP
    PYDOCLINT --> TEMP
    LINKCHECK --> TEMP
    NOBRANCH --> TEMP
```

**Disabled Quality Tools Status**

These tools are commented out in the configuration, suggesting they may be re-enabled in the future once properly configured for the project's needs.

Sources: [.pre-commit-config.yaml:52-73]()

## Testing Framework

### Test Dependencies

The project includes comprehensive testing dependencies managed through the development dependency group:

```mermaid
graph TD
    subgraph "Development Dependencies"
        BLACK["black - Code Formatting"]
        ISORT["isort - Import Sorting"]  
        MYPY["mypy - Type Checking"]
        PYTEST["pytest - Test Framework"]
        RUFF["ruff - Linting"]
    end
    
    subgraph "Test Infrastructure"
        TESTFILES["Test Files"]
        FIXTURES["Test Fixtures"]
        COVERAGE["Coverage Reports"]
    end
    
    PYTEST --> TESTFILES
    PYTEST --> FIXTURES
    PYTEST --> COVERAGE
    
    subgraph "Quality Assurance"
        BLACKFORMAT["Code Formatting"]
        IMPORTORDER["Import Organization"]
        TYPECHECK["Type Validation"]
        LINTING["Code Linting"]
    end
    
    BLACK --> BLACKFORMAT
    ISORT --> IMPORTORDER
    MYPY --> TYPECHECK
    RUFF --> LINTING
```

**Testing and Quality Infrastructure**

The testing setup includes `pytest` as the primary testing framework, with supporting tools for code quality and type checking.

Sources: [uv.lock:269-276]()

### Test Configuration

Test configuration details are managed through `pytest` with additional support from:
- **iniconfig**: Configuration file parsing for test setup
- **exceptiongroup**: Enhanced exception handling for test failures

Sources: [uv.lock:227-233](), [uv.lock:158-164]()

## Dependency Management

### UV Lock File Structure

The project uses `uv` for dependency management with a comprehensive lock file:

```mermaid
graph TD
    subgraph "Core Dependencies"
        PYDANTIC["pydantic - Data Validation"]
        JINJA2["jinja2 - Template Engine"]
        PILLOW["pillow - Image Processing"]
        PYYAML["pyyaml - YAML Processing"]
        RICH["rich - Terminal Formatting"]
        TIKTOKEN["tiktoken - Tokenization"]
    end
    
    subgraph "Optional Groups"
        DEV["dev - Development Tools"]
        TORCH["torch - ML Framework"]
    end
    
    subgraph "Dev Dependencies"
        DEVBLACK["black"]
        DEVISORT["isort"]  
        DEVMYPY["mypy"]
        DEVPYTEST["pytest"]
        DEVRUFF["ruff"]
    end
    
    subgraph "Torch Dependencies"
        TORCHLIB["torch"]
        TORCHVISION["torchvision"]
        BLOBFILE["blobfile"]
        FAIRSCALE["fairscale"]
        FBGEMMGPU["fbgemm-gpu"]
        FIRE["fire"]
    end
    
    DEV --> DEVBLACK
    DEV --> DEVISORT
    DEV --> DEVMYPY
    DEV --> DEVPYTEST
    DEV --> DEVRUFF
    
    TORCH --> TORCHLIB
    TORCH --> TORCHVISION
    TORCH --> BLOBFILE
    TORCH --> FAIRSCALE
    TORCH --> FBGEMMGPU
    TORCH --> FIRE
```

**Dependency Architecture**

The dependency structure separates core functionality from optional development and PyTorch-specific dependencies, allowing for flexible installation based on use case.

Sources: [uv.lock:257-285]()

### Python Version Requirements

The project supports Python 3.10+ with resolution markers for different Python versions:

| Python Version | Support Level |
|----------------|---------------|
| >= 3.10 | Required minimum |
| >= 3.12 | Full feature support |
| < 3.12 | Legacy compatibility markers |

Sources: [uv.lock:2-6]()

## Build and Development Environment

### Environment Setup

The development environment is configured through several key files:

1. **uv.lock**: Provides reproducible dependency resolution
2. **.pre-commit-config.yaml**: Enforces code quality standards
3. **.ruff.toml**: Configures linting and formatting rules

### CI/CD Integration

The pre-commit configuration includes CI-specific settings:

```mermaid
graph LR
    subgraph "CI Configuration"
        AUTOFIX["autofix_commit_msg"]
        AUTOUPDATE["autoupdate_commit_msg"]
    end
    
    subgraph "Automated Actions"
        PRECOMMITCI["pre-commit.ci"]
        FORMATTING["🎨 Auto format"]
        UPDATES["⬆ Auto update"]
    end
    
    AUTOFIX --> FORMATTING
    AUTOUPDATE --> UPDATES
    PRECOMMITCI --> FORMATTING
    PRECOMMITCI --> UPDATES
```

**CI/CD Integration Points**

The configuration enables automated formatting and dependency updates through pre-commit.ci integration.

Sources: [.pre-commit-config.yaml:88-91]()

## Development Commands and Workflows

### Common Development Tasks

| Task | Command | Purpose |
|------|---------|---------|
| Install dependencies | `uv sync` | Install all project dependencies |
| Install dev dependencies | `uv sync --group dev` | Install development tools |
| Install torch dependencies | `uv sync --group torch` | Install PyTorch ecosystem |
| Run pre-commit | `pre-commit run --all-files` | Execute all quality checks |
| Run tests | `pytest` | Execute test suite |
| Format code | `ruff format` | Apply code formatting |
| Lint code | `ruff check` | Run linting checks |

### File Exclusions

The development tools are configured to exclude certain files and directories:

- Build artifacts: `./build`, `./venv`
- Documentation: `./docs/*`
- Git metadata: `./.git`
- Type stubs: `*.pyi`
- Configuration files: `.pre-commit-config.yaml`, `*.md`, `.flake8`

Sources: [.ruff.toml:27-37]()

This development and testing infrastructure ensures code quality, consistency, and reliability across the llama-models codebase while providing developers with automated tools that streamline the contribution process.

---

