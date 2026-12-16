<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the development practices, tools, and workflows for contributing to the asm-differ project. It covers the essential setup requirements, code quality standards, and contribution process.

For detailed information on specific topics, see:
- [Development Environment Setup](#8.1) - Installing dependencies and setting up Poetry
- [Code Quality and Type Checking](#8.2) - black, mypy, and pre-commit hooks
- [Testing](#8.3) - Running and writing tests
- [CI/CD Pipeline](#8.4) - GitHub Actions workflows

**Sources:** [README.md:42-58]()

## Overview

The asm-differ project follows modern Python development practices with automated quality checks at multiple stages. The project uses Poetry for dependency management, enforces type safety with mypy, maintains consistent formatting with black, and validates changes through automated CI/CD pipelines.

The targeted Python version is 3.7, though the project currently requires Python >= 3.9 in `pyproject.toml`.

**Sources:** [README.md:42-58](), [pyproject.toml:11]()

## Development Workflow

```mermaid
graph TB
    Clone["Clone Repository<br/>github.com/simonlindholm/asm-differ"]
    Install["Install Dependencies<br/>poetry install"]
    Code["Write Code in diff.py"]
    Format["Format Code<br/>black diff.py"]
    TypeCheck["Type Check<br/>mypy diff.py"]
    Test["Run Tests<br/>python test.py"]
    Commit["git commit"]
    PreCommit["Pre-commit Hook<br/>.pre-commit-config.yaml"]
    Push["git push"]
    CI["GitHub Actions CI<br/>.github/workflows/"]
    
    Clone --> Install
    Install --> Code
    Code --> Format
    Format --> TypeCheck
    TypeCheck --> Test
    Test --> Commit
    Commit --> PreCommit
    PreCommit -->|"Pass"| Push
    PreCommit -->|"Fail"| Format
    Push --> CI
    CI -->|"Pass"| Merge["Ready to Merge"]
    CI -->|"Fail"| Code
    
    style Clone fill:#f9f9f9
    style Install fill:#f9f9f9
    style CI fill:#f9f9f9
    style Merge fill:#f9f9f9
```

**Sources:** [README.md:42-58]()

## Development Tools and Infrastructure

The project uses several tools to maintain code quality and consistency. The following diagram maps development activities to specific files and tools in the codebase:

```mermaid
graph LR
    subgraph "Dependency Management"
        PyProject["pyproject.toml<br/>Package metadata<br/>Dependencies"]
        PoetryLock["poetry.lock<br/>Locked versions"]
    end
    
    subgraph "Code Quality Tools"
        Black["black<br/>Code formatter"]
        Mypy["mypy<br/>Type checker<br/>mypy.ini config"]
        PreCommit[".pre-commit-config.yaml<br/>Pre-commit hooks"]
    end
    
    subgraph "Testing"
        TestPy["test.py<br/>Unit tests"]
    end
    
    subgraph "CI/CD"
        GHActions[".github/workflows/<br/>Automated checks"]
    end
    
    subgraph "Source Code"
        DiffPy["diff.py<br/>Main source file"]
        DiffSettings["diff_settings.py<br/>Project config"]
    end
    
    PyProject -->|"defines"| PoetryLock
    Black -->|"formats"| DiffPy
    Mypy -->|"type-checks"| DiffPy
    PreCommit -->|"runs"| Black
    TestPy -->|"validates"| DiffPy
    GHActions -->|"runs"| Black
    GHActions -->|"runs"| Mypy
    GHActions -->|"runs"| TestPy
```

**Sources:** [README.md:42-58](), [pyproject.toml:1-21]()

## Required Tools

| Tool | Purpose | Configuration File |
|------|---------|-------------------|
| Poetry | Dependency management and packaging | `pyproject.toml`, `poetry.lock` |
| black | Code formatting (enforces PEP 8 style) | (uses defaults) |
| mypy | Static type checking | `mypy.ini` |
| pre-commit | Git hook management | `.pre-commit-config.yaml` |

**Sources:** [README.md:42-58](), [pyproject.toml:1-21]()

## Core Dependencies

The project depends on the following external libraries defined in `pyproject.toml`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `colorama` | ^0.4.6 | Cross-platform colored terminal output |
| `watchdog` | ^6.0.0 | Filesystem event monitoring for watch mode |
| `levenshtein` | ^0.27.1 | String edit distance calculations (via `rapidfuzz`) |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling |

The `levenshtein` package depends on `rapidfuzz` (version ^3.9.0) for its implementation.

**Sources:** [pyproject.toml:10-15](), [poetry.lock:1-290]()

## Code Quality Standards

The project enforces strict code quality standards through automated tools:

```mermaid
graph TD
    Code["Code Changes"]
    
    subgraph "Local Checks (Optional)"
        ManualBlack["black diff.py"]
        ManualMypy["mypy diff.py"]
        ManualTest["python test.py"]
    end
    
    subgraph "Pre-commit Hooks"
        PreBlack["black formatting"]
    end
    
    subgraph "CI Checks (Required)"
        CIBlack["black --check"]
        CIMypy["mypy type checking"]
        CITest["test.py execution"]
        CIPoetry["poetry lock --check"]
    end
    
    Code --> ManualBlack
    ManualBlack --> ManualMypy
    ManualMypy --> ManualTest
    ManualTest --> GitCommit["git commit"]
    
    Code --> GitCommit
    GitCommit --> PreBlack
    PreBlack -->|"Pass"| GitPush["git push"]
    PreBlack -->|"Fail"| Code
    
    GitPush --> CIBlack
    CIBlack --> CIMypy
    CIMypy --> CITest
    CITest --> CIPoetry
    CIPoetry -->|"All Pass"| Success["CI Success"]
    CIPoetry -->|"Any Fail"| Failure["CI Failure"]
```

**Sources:** [README.md:46-52]()

### Type Annotations

All Python code must include type annotations. The `mypy` type checker must pass without errors. This is enforced both locally (if configured) and in CI.

Example from the main codebase:
```python
def process(src_file: str, ...) -> Optional[Function]:
```

**Sources:** [README.md:52]()

### Code Formatting

The project uses `black` for consistent code formatting. You can either:

1. **Run manually:** `black diff.py` before committing
2. **Use pre-commit hooks:** Automatically format on commit

To set up pre-commit hooks:
```bash
pip install pre-commit black
pre-commit install
```

**Sources:** [README.md:46-50]()

## Testing Strategy

The project includes unit tests in `test.py`. While a comprehensive regression test suite is still missing, there are plans to add one using decomp.me scratches as a corpus.

See [Testing](#8.3) for detailed information on running and writing tests.

**Sources:** [README.md:54-55]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant PreCommit as "Pre-commit Hooks"
    participant GH as "GitHub"
    participant CI as "CI Pipeline"
    
    Dev->>Local: "Clone repository"
    Dev->>Local: "poetry install"
    Dev->>Local: "Make code changes"
    
    opt Optional Local Validation
        Dev->>Local: "black diff.py"
        Dev->>Local: "mypy diff.py"
        Dev->>Local: "python test.py"
    end
    
    Dev->>Local: "git add & commit"
    Local->>PreCommit: "Trigger hooks"
    PreCommit->>PreCommit: "Run black formatter"
    
    alt Formatting Issues
        PreCommit-->>Dev: "Abort commit, fix formatting"
    else Formatted Correctly
        PreCommit->>Local: "Allow commit"
        Dev->>GH: "git push / create PR"
        GH->>CI: "Trigger workflows"
        
        par Parallel CI Checks
            CI->>CI: "black --check"
            CI->>CI: "mypy"
            CI->>CI: "python test.py"
            CI->>CI: "poetry lock --check"
        end
        
        alt Any Check Fails
            CI-->>GH: "Mark PR as failing"
            GH-->>Dev: "Review failures"
        else All Checks Pass
            CI->>GH: "Mark PR as passing"
            GH->>Dev: "Ready for review/merge"
        end
    end
```

**Sources:** [README.md:42-58]()

## Quick Start for Contributors

To start contributing to asm-differ:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/simonlindholm/asm-differ.git
   cd asm-differ
   ```

2. **Install Poetry** (if not already installed):
   ```bash
   pip install poetry
   ```

3. **Install dependencies:**
   ```bash
   poetry install
   ```

4. **Set up pre-commit hooks** (optional but recommended):
   ```bash
   pip install pre-commit
   pre-commit install
   ```

5. **Make your changes** and ensure quality:
   ```bash
   black diff.py
   mypy diff.py
   python test.py
   ```

6. **Commit and push:**
   ```bash
   git add .
   git commit -m "Description of changes"
   git push
   ```

For detailed instructions on each step, see:
- [Development Environment Setup](#8.1)
- [Code Quality and Type Checking](#8.2)
- [Testing](#8.3)

**Sources:** [README.md:42-50](), [pyproject.toml:1-21]()

## File Organization

The key files for development are:

| File | Purpose |
|------|---------|
| `diff.py` | Main source file containing all core logic |
| `test.py` | Unit test suite |
| `diff_settings.py` | Example project configuration |
| `pyproject.toml` | Poetry package configuration and dependencies |
| `poetry.lock` | Locked dependency versions |
| `mypy.ini` | Type checker configuration |
| `.pre-commit-config.yaml` | Pre-commit hook configuration |
| `.github/workflows/` | CI/CD workflow definitions |

**Sources:** [README.md:1-58](), [pyproject.toml:1-21]()

## Next Steps

For detailed information on specific development topics:

- **[Development Environment Setup](#8.1)** - Complete guide to installing Poetry and dependencies
- **[Code Quality and Type Checking](#8.2)** - Detailed documentation on black, mypy, and pre-commit configuration
- **[Testing](#8.3)** - How to run tests, write new tests, and understand the test structure
- **[CI/CD Pipeline](#8.4)** - Documentation of GitHub Actions workflows and automated checks

**Sources:** [README.md:42-58]()

---

