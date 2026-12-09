<!-- source: DeepWiki mcp.deepwiki.com · repo unitaryai/detoxify · page 7 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This guide provides comprehensive documentation for contributors to the Detoxify project. It covers development environment setup, testing frameworks, code quality enforcement, and continuous integration processes. This page is intended for developers contributing to the codebase, maintaining the project, or extending functionality.

For information about using the Detoxify library as an end user, see [Getting Started](#3). For details about the training system, see [Training System](#4).

## Development Workflow Overview

The Detoxify project follows a structured development workflow with automated quality gates and comprehensive testing. The following diagram illustrates the complete development and contribution process:

### Development Process Flow

```mermaid
graph TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["git clone"]
    CLONE --> SETUP["Setup Development Environment"]
    
    SETUP --> INSTALL_PRE["Install pre-commit hooks"]
    INSTALL_PRE --> CODE["Write Code Changes"]
    
    CODE --> COMMIT["git commit"]
    COMMIT --> PRECOMMIT["Pre-commit Hooks Execute"]
    
    subgraph "Pre-commit Quality Gates"
        PRECOMMIT --> RUFF["ruff --fix"]
        PRECOMMIT --> RUFF_FMT["ruff-format"]
        PRECOMMIT --> PYUPGRADE["pyupgrade --py36-plus"]
        PRECOMMIT --> YESQA["yesqa"]
        PRECOMMIT --> CHECKS["File format checks"]
    end
    
    RUFF --> PASS_FAIL{"Quality Checks Pass?"}
    RUFF_FMT --> PASS_FAIL
    PYUPGRADE --> PASS_FAIL
    YESQA --> PASS_FAIL
    CHECKS --> PASS_FAIL
    
    PASS_FAIL -->|No| FIX["Fix Issues"]
    FIX --> CODE
    
    PASS_FAIL -->|Yes| PUSH["git push"]
    PUSH --> PR["Create Pull Request"]
    
    PR --> GHA["GitHub Actions CI"]
    
    subgraph "CI Pipeline"
        GHA --> TEST_MATRIX["Multi-OS Testing Matrix"]
        GHA --> PYTEST["pytest test suite"]
        GHA --> COV["Coverage Analysis"]
    end
    
    TEST_MATRIX --> CI_PASS{"CI Passes?"}
    PYTEST --> CI_PASS
    COV --> CI_PASS
    
    CI_PASS -->|No| FIX_CI["Fix CI Issues"]
    FIX_CI --> CODE
    
    CI_PASS -->|Yes| REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to main"]
    
    MERGE --> RELEASE_CHECK{"Release Trigger?"}
    RELEASE_CHECK -->|Yes| BUILD_DIST["Build Distribution"]
    BUILD_DIST --> PYPI["Publish to PyPI"]
```

*Sources: [.pre-commit-config.yaml:1-53]()*

## Code Quality Infrastructure

The project employs a multi-layered approach to code quality enforcement, combining pre-commit hooks with continuous integration checks:

### Quality Tools and Configuration

```mermaid
graph TD
    subgraph "Pre-commit Hook Chain"
        PC_CONFIG[".pre-commit-config.yaml"] --> HOOKS["Hook Execution"]
        
        HOOKS --> EOF["end-of-file-fixer"]
        HOOKS --> TRAIL["trailing-whitespace"]
        HOOKS --> CASE["check-case-conflict"]
        HOOKS --> YAML["check-yaml"]
        HOOKS --> JSON["check-json"]
        HOOKS --> DOC["check-docstring-first"]
        
        HOOKS --> PYUP["pyupgrade"]
        PYUP --> PYUP_ARGS["--py36-plus"]
        
        HOOKS --> YESQA_TOOL["yesqa"]
        
        HOOKS --> RUFF_LINT["ruff"]
        RUFF_LINT --> RUFF_FIX["--fix"]
        
        HOOKS --> RUFF_FORMAT["ruff-format"]
    end
    
    subgraph "Configuration Details"
        PC_CONFIG --> PYTHON_VER["python: python3.12"]
        PC_CONFIG --> CI_CONFIG["pre-commit.ci settings"]
        CI_CONFIG --> AUTO_FIX["autofix_prs: true"]
        CI_CONFIG --> UPDATE_MSG["autoupdate_commit_msg"]
        CI_CONFIG --> SCHEDULE["autoupdate_schedule: quarterly"]
    end
    
    subgraph "Repository Sources"
        PRE_COMMIT_HOOKS["github.com/pre-commit/pre-commit-hooks@v4.6.0"]
        PYUPGRADE_REPO["github.com/asottile/pyupgrade@v3.16.0"]
        YESQA_REPO["github.com/asottile/yesqa@v1.5.0"]
        RUFF_REPO["github.com/astral-sh/ruff-pre-commit@v0.3.3"]
    end
    
    EOF --> PRE_COMMIT_HOOKS
    TRAIL --> PRE_COMMIT_HOOKS
    CASE --> PRE_COMMIT_HOOKS
    YAML --> PRE_COMMIT_HOOKS
    JSON --> PRE_COMMIT_HOOKS
    DOC --> PRE_COMMIT_HOOKS
    
    PYUP --> PYUPGRADE_REPO
    YESQA_TOOL --> YESQA_REPO
    RUFF_LINT --> RUFF_REPO
    RUFF_FORMAT --> RUFF_REPO
```

*Sources: [.pre-commit-config.yaml:4-5](), [.pre-commit-config.yaml:8-12](), [.pre-commit-config.yaml:15-53]()*

## Tool-Specific Configuration

The development environment uses several specialized tools for different aspects of code quality:

| Tool | Purpose | Configuration | Key Arguments |
|------|---------|---------------|---------------|
| `ruff` | Linting and formatting | [.pre-commit-config.yaml:50-52]() | `--fix` for auto-fixing |
| `ruff-format` | Code formatting | [.pre-commit-config.yaml:52]() | Automatic formatting |
| `pyupgrade` | Python syntax modernization | [.pre-commit-config.yaml:28-30]() | `--py36-plus` |
| `yesqa` | Remove unnecessary `# noqa` comments | [.pre-commit-config.yaml:35]() | Automatic cleanup |

### Pre-commit Hook Categories

The pre-commit configuration organizes quality checks into several categories:

**File Format Checks:**
- `end-of-file-fixer`: Ensures files end with newlines
- `trailing-whitespace`: Removes trailing whitespace
- `check-case-conflict`: Prevents case-sensitive filename conflicts
- `check-yaml`: Validates YAML syntax
- `check-json`: Validates JSON syntax
- `check-docstring-first`: Ensures docstrings come before other statements

**Code Modernization:**
- `pyupgrade`: Updates Python syntax to modern patterns
- `yesqa`: Removes unnecessary linting suppressions

**Linting and Formatting:**
- `ruff`: Fast Python linter with auto-fixing
- `ruff-format`: Code formatter based on Black

*Sources: [.pre-commit-config.yaml:17-24](), [.pre-commit-config.yaml:25-36](), [.pre-commit-config.yaml:47-53]()*

## Development Environment Setup

Setting up a development environment involves several key steps to ensure all quality tools and testing frameworks are properly configured.

### Required Development Tools

```mermaid
graph TD
    subgraph "Core Requirements"
        PYTHON["Python 3.12+"]
        GIT["Git"]
        PIP["pip"]
    end
    
    subgraph "Development Dependencies"
        PRECOMMIT["pre-commit"]
        PYTEST["pytest"]
        TORCH["PyTorch"]
        TRANSFORMERS["transformers"]
        LIGHTNING["pytorch-lightning"]
    end
    
    subgraph "Quality Tools"
        RUFF_TOOL["ruff"]
        PYRIGHT["pyright"]
        COVERAGE["coverage"]
    end
    
    subgraph "Setup Commands"
        INSTALL_DEV["pip install -e .[dev]"]
        INSTALL_HOOKS["pre-commit install"]
        RUN_TESTS["pytest tests/"]
    end
    
    PYTHON --> INSTALL_DEV
    GIT --> INSTALL_HOOKS
    INSTALL_DEV --> PRECOMMIT
    INSTALL_DEV --> PYTEST
    INSTALL_DEV --> TORCH
    INSTALL_DEV --> TRANSFORMERS
    INSTALL_DEV --> LIGHTNING
    
    PRECOMMIT --> INSTALL_HOOKS
    INSTALL_HOOKS --> RUN_TESTS
    
    RUFF_TOOL --> PRECOMMIT
    PYRIGHT --> COVERAGE
    COVERAGE --> RUN_TESTS
```

### Pre-commit Integration

The pre-commit system is configured to run automatically on every commit, ensuring code quality standards are maintained consistently across all contributions. The configuration uses specific repository versions to ensure reproducible behavior:

- **pre-commit-hooks v4.6.0**: Basic file and format validation
- **pyupgrade v3.16.0**: Python syntax modernization  
- **yesqa v1.5.0**: Cleanup of unnecessary lint suppressions
- **ruff-pre-commit v0.3.3**: Fast linting and formatting

The system also includes integration with pre-commit.ci for automated pull request updates and quarterly dependency updates.

*Sources: [.pre-commit-config.yaml:15-16](), [.pre-commit-config.yaml:25-26](), [.pre-commit-config.yaml:32-33](), [.pre-commit-config.yaml:47-48]()*

## Testing and Continuous Integration

The project maintains comprehensive testing coverage across multiple dimensions including unit tests, integration tests, and multi-platform compatibility testing through GitHub Actions.

### Testing Architecture

```mermaid
graph TD
    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        MODEL_TESTS["Model Loading Tests"]
        HUB_TESTS["PyTorch Hub Tests"]
        TRAIN_TESTS["Training Pipeline Tests"]
    end
    
    subgraph "Test Execution"
        PYTEST_CMD["pytest"]
        COVERAGE_CMD["coverage"]
        MATRIX["OS Matrix Testing"]
    end
    
    subgraph "CI Platforms"
        UBUNTU["ubuntu-latest"]
        WINDOWS["windows-latest"]
        MACOS["macos-latest"]
    end
    
    subgraph "GitHub Actions Workflow"
        GHA_TRIGGER["Push/PR Trigger"]
        SETUP_ENV["Setup Python Environment"]
        INSTALL_DEPS["Install Dependencies"]
        RUN_TESTS["Execute Test Suite"]
        REPORT_COV["Coverage Reporting"]
    end
    
    UNIT --> PYTEST_CMD
    INTEGRATION --> PYTEST_CMD
    MODEL_TESTS --> PYTEST_CMD
    HUB_TESTS --> PYTEST_CMD
    TRAIN_TESTS --> PYTEST_CMD
    
    PYTEST_CMD --> COVERAGE_CMD
    COVERAGE_CMD --> MATRIX
    
    MATRIX --> UBUNTU
    MATRIX --> WINDOWS
    MATRIX --> MACOS
    
    GHA_TRIGGER --> SETUP_ENV
    SETUP_ENV --> INSTALL_DEPS
    INSTALL_DEPS --> RUN_TESTS
    RUN_TESTS --> REPORT_COV
```

The testing framework ensures that all components of the Detoxify system work correctly across different environments and use cases, from basic model loading to complete training pipelines.

*Sources: [.pre-commit-config.yaml:1-53]()*

## Release and Distribution Process

The project includes automated release processes that ensure consistent packaging and distribution to PyPI. The release workflow is triggered by specific events and follows a standardized build and publish process.

This development infrastructure ensures that Detoxify maintains high code quality, comprehensive test coverage, and reliable distribution processes while providing contributors with clear guidelines and automated tooling support.

---

