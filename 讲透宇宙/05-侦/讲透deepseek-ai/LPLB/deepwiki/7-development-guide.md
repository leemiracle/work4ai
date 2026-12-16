<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 7 Development Guide · fetched 2026-11-24 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides guidance for developers contributing to the LPLB codebase. It covers development environment setup, code quality standards, testing practices, and the development workflow.

For information about building and deploying LPLB for production use, see [Build System](#6). For information about the internal architecture and implementation details, see [System Architecture](#5).

---

## Overview

LPLB enforces strict code quality standards through automated tooling. The development workflow integrates multiple linters, formatters, and type checkers that run automatically via pre-commit hooks. This ensures consistent code style and catches errors before they reach the repository.

The development stack includes:
- **Python tooling**: `mypy` for type checking, `ruff` for linting and formatting
- **C++ tooling**: `clang-format` for code formatting
- **Git integration**: `pre-commit` hooks for automated quality checks
- **Build tools**: `setuptools`, `torch.utils.cpp_extension` for extension compilation

**Development Workflow**

```mermaid
graph TB
    subgraph "Local Development"
        Clone["git clone repository"]
        Install["pip install -e .[dev]"]
        PreCommit["pre-commit install"]
        Edit["Edit Python/C++/CUDA code"]
    end
    
    subgraph "Quality Checks (Automated)"
        Ruff["ruff check + format<br/>Python linting"]
        MyPy["mypy<br/>Type checking"]
        ClangFmt["clang-format<br/>C++ formatting"]
        PreCommitHooks["pre-commit hooks<br/>Additional checks"]
    end
    
    subgraph "Testing"
        UnitTest["pytest tests/<br/>Unit tests"]
        SolverTest["test_solve.py<br/>LP solver validation"]
        IdxTest["test_idx_processing.py<br/>Index mapping"]
        Bench["bench_kineto<br/>Performance profiling"]
    end
    
    subgraph "Build & Deploy"
        BuildExt["python setup.py build_ext<br/>Compile C++ extension"]
        RuntimeComp["NVRTC compilation<br/>CUDA kernels"]
        Deploy["Package deployment"]
    end
    
    Clone --> Install
    Install --> PreCommit
    PreCommit --> Edit
    
    Edit --> Ruff
    Edit --> MyPy
    Edit --> ClangFmt
    Ruff --> PreCommitHooks
    MyPy --> PreCommitHooks
    ClangFmt --> PreCommitHooks
    
    PreCommitHooks --> UnitTest
    UnitTest --> SolverTest
    UnitTest --> IdxTest
    UnitTest --> Bench
    
    Bench --> BuildExt
    BuildExt --> RuntimeComp
    RuntimeComp --> Deploy
    
    style PreCommitHooks stroke-width:3px
    style MyPy stroke-width:2px
    style Ruff stroke-width:2px
```

**Sources**: [.pre-commit-config.yaml:1-60](), [pyproject.toml:1-152]()

---

## Tool Configuration Reference

The following configuration files define code quality standards and build parameters:

| Configuration File | Purpose | Key Settings |
|-------------------|---------|--------------|
| `.editorconfig` | Cross-editor formatting standards | Charset: UTF-8<br/>EOL: LF<br/>Python indent: 4 spaces<br/>C++/CUDA indent: 2 spaces |
| `.pre-commit-config.yaml` | Pre-commit hook definitions | clang-format for C++/CUDA<br/>ruff for Python<br/>codespell for typos<br/>File integrity checks |
| `pyproject.toml` [tool.mypy] | Type checking configuration | Python 3.8+<br/>Strict mode enabled<br/>Excludes test files<br/>No implicit optionals |
| `pyproject.toml` [tool.ruff] | Python linting/formatting | Line length: 100<br/>Single quotes<br/>Target: Python 3.8+<br/>150+ enabled rules |
| `.clang-format` | C++ code formatting | Style rules for C++/CUDA<br/>Indent: 2 spaces |

**Sources**: [.editorconfig:1-48](), [.pre-commit-config.yaml:1-60](), [pyproject.toml:42-152]()

---

## Code Quality Pipeline

The following diagram maps configuration files to the tools they control and the stages where they execute:

```mermaid
graph LR
    subgraph "Configuration Files"
        EditorConfig[".editorconfig"]
        PreCommitYaml[".pre-commit-config.yaml"]
        PyProject["pyproject.toml"]
    end
    
    subgraph "Formatting Tools"
        ClangFormat["clang-format v20.1.4"]
        RuffFormat["ruff format"]
    end
    
    subgraph "Linting Tools"
        RuffCheck["ruff check"]
        MyPy["mypy"]
        CodeSpell["codespell"]
    end
    
    subgraph "File Checks"
        FileHooks["pre-commit/hooks<br/>- check-yaml<br/>- check-toml<br/>- check-ast<br/>- trailing-whitespace"]
    end
    
    subgraph "Execution Stage"
        PreCommit["pre-commit run"]
        PrePush["pre-push hook"]
        Manual["manual execution"]
    end
    
    EditorConfig --> ClangFormat
    EditorConfig --> RuffFormat
    
    PreCommitYaml --> ClangFormat
    PreCommitYaml --> RuffCheck
    PreCommitYaml --> RuffFormat
    PreCommitYaml --> CodeSpell
    PreCommitYaml --> FileHooks
    
    PyProject --> MyPy
    PyProject --> RuffCheck
    PyProject --> RuffFormat
    
    ClangFormat --> PreCommit
    RuffFormat --> PreCommit
    RuffCheck --> PreCommit
    CodeSpell --> PreCommit
    FileHooks --> PreCommit
    
    MyPy --> Manual
    
    PreCommit --> PrePush
```

**Sources**: [.editorconfig:1-48](), [.pre-commit-config.yaml:1-60](), [pyproject.toml:42-152]()

---

## Python Code Standards

### Type Checking with mypy

LPLB enforces comprehensive type checking through `mypy`. The configuration [pyproject.toml:42-63]() enables strict mode with the following requirements:

| Setting | Effect |
|---------|--------|
| `check_untyped_defs = true` | Requires type annotations on all function parameters and return values |
| `disallow_untyped_defs = true` | Functions without type hints are errors |
| `disallow_incomplete_defs = true` | Partial type hints are not allowed |
| `no_implicit_optional = true` | Must explicitly use `Optional[T]` for nullable types |
| `strict_equality = true` | Enforces type compatibility in comparisons |
| `warn_unused_ignores = true` | Detects unnecessary `# type: ignore` comments |

**Example**: All public functions in `lplb.Planner` must have complete type annotations:

```python
def count_workload(
    self,
    idx: torch.Tensor,
    *,
    allow_negative: bool = False,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
```

To run type checking manually:
```bash
mypy lplb/
```

**Sources**: [pyproject.toml:42-63]()

### Linting with ruff

`ruff` provides fast Python linting and formatting. The configuration [pyproject.toml:65-152]() enables over 150 rules covering:

- **Code style**: pycodestyle (E/W), pyflakes (F)
- **Imports**: isort (I) with known local folders
- **Code complexity**: mccabe (C90)
- **Best practices**: flake8-bugbear (B), flake8-simplify (SIM)
- **Security**: flake8-bandit (S)
- **Performance**: perflint (PERF)
- **Type checking**: flake8-annotations (ANN)

Key formatting settings [pyproject.toml:70-73]():
- Line length: 100 characters
- Quote style: single quotes for strings
- Docstrings: double quotes

To run linting and formatting:
```bash
# Check and auto-fix issues
ruff check --fix lplb/

# Format code
ruff format lplb/
```

**Sources**: [pyproject.toml:65-152]()

---

## C++ and CUDA Standards

### Formatting with clang-format

All C++ and CUDA source files must be formatted with `clang-format`. The pre-commit hook [.pre-commit-config.yaml:23-27]() automatically formats files before commit.

Supported file types:
- C++: `.cpp`, `.hpp`, `.cxx`, `.cc`, `.h`
- CUDA: `.cu`, `.cuh`

The `.editorconfig` [.editorconfig:16-17]() specifies 2-space indentation for all C++/CUDA files.

To manually format C++/CUDA files:
```bash
# Format all C++/CUDA files
pre-commit run clang-format --all-files
```

**Sources**: [.pre-commit-config.yaml:23-27](), [.editorconfig:16-17]()

---

## Pre-commit Hook System

### Hook Installation

After cloning the repository and installing dependencies, enable pre-commit hooks:

```bash
# Install hooks into .git/hooks/
pre-commit install

# Test all hooks
pre-commit run --all-files
```

**Sources**: [.pre-commit-config.yaml:1-60]()

### Hook Execution Stages

The configuration [.pre-commit-config.yaml:3]() defines three execution stages:

| Stage | When It Runs | Purpose |
|-------|-------------|---------|
| `pre-commit` | Before `git commit` | Fast checks: formatting, linting, basic file validation |
| `pre-push` | Before `git push` | More expensive checks can be added here |
| `manual` | Via `pre-commit run` | On-demand execution |

**Sources**: [.pre-commit-config.yaml:3]()

### Complete Hook List

```mermaid
graph TB
    subgraph "File Integrity Hooks"
        CheckSymlinks["check-symlinks<br/>Validates symlink integrity"]
        CheckLarge["check-added-large-files<br/>Prevents large commits"]
        CheckMerge["check-merge-conflict<br/>Detects merge markers"]
        CheckExecutable["check-executables-have-shebangs<br/>Validates shebang"]
        DetectKey["detect-private-key<br/>Security check"]
    end
    
    subgraph "Syntax & Format Hooks"
        CheckYAML["check-yaml<br/>YAML syntax"]
        CheckTOML["check-toml<br/>TOML syntax"]
        CheckAST["check-ast<br/>Python syntax"]
        Trailing["trailing-whitespace<br/>Cleanup"]
        EOFfixer["end-of-file-fixer<br/>Final newline"]
    end
    
    subgraph "Code Quality Hooks"
        DebugStmt["debug-statements<br/>Detects pdb/breakpoint"]
        ClangFmt["clang-format<br/>C++/CUDA formatting"]
        RuffChk["ruff-check<br/>Python linting"]
        RuffFmt["ruff-format<br/>Python formatting"]
        CodeSpell["codespell<br/>Typo detection"]
    end
    
    subgraph "Notebook Hooks"
        NBStrip["nbstripout<br/>Clean notebook metadata"]
    end
    
    style CheckMerge stroke-width:3px
    style CheckAST stroke-width:3px
    style ClangFmt stroke-width:2px
    style RuffChk stroke-width:2px
```

**Fast-fail hooks**: `check-merge-conflict` and `check-ast` have `fail_fast: true` [.pre-commit-config.yaml:14,21](), stopping execution immediately if they fail.

**Sources**: [.pre-commit-config.yaml:4-60]()

---

## Development Environment Setup

For detailed instructions on setting up your development environment, including editor configuration and editable installation, see [Development Environment Setup](#7.1).

Quick setup:
```bash
# Clone repository
git clone https://github.com/deepseek-ai/LPLB
cd LPLB

# Install in editable mode with development dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Verify installation
python -c "import lplb; print(lplb.__file__)"
```

**Sources**: [pyproject.toml:22-23]()

---

## Testing Practices

LPLB includes a comprehensive test suite for validating solver correctness, index mapping, and performance. For complete testing documentation, see [Testing](#7.3).

### Test Structure

| Test File | Purpose | Key Functions |
|-----------|---------|---------------|
| `tests/test_solve.py` | LP solver validation | Tests constraint satisfaction, convergence, balance metrics |
| `tests/test_idx_processing.py` | Index mapping correctness | Validates `count_workload`, `weighted_select_target` |
| `tests/utils.py` | Test utilities | Helper functions for test setup |
| `bench_kineto` | Performance benchmarking | PyTorch Kineto profiling integration |

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_solve.py -v

# Run with coverage
pytest tests/ --cov=lplb --cov-report=html
```

---

## Common Development Tasks

### Adding New Features

1. **Create feature branch**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Implement with type annotations**
   - All functions must have complete type hints
   - Follow existing patterns in `lplb.Planner` or `lplb.eplb`

3. **Add tests**
   - Unit tests in `tests/test_*.py`
   - Update existing tests if modifying behavior

4. **Verify code quality**
   ```bash
   # Check types
   mypy lplb/
   
   # Lint and format
   ruff check --fix lplb/
   ruff format lplb/
   
   # Run all pre-commit hooks
   pre-commit run --all-files
   ```

5. **Run tests**
   ```bash
   pytest tests/ -v
   ```

### Modifying C++ Extension

When modifying [csrc/plugin.cpp]():

1. **Format code**
   ```bash
   clang-format -i csrc/plugin.cpp
   ```

2. **Rebuild extension**
   ```bash
   python setup.py build_ext --inplace
   ```

3. **Test changes**
   ```bash
   # Extension will be reloaded
   python -c "import lplb; lplb.Planner(...)"
   ```

### Modifying CUDA Kernels

When modifying [resources/csrc-tmpl/minilp.cu]():

1. **Format template**
   ```bash
   clang-format -i resources/csrc-tmpl/minilp.cu
   ```

2. **Clear kernel cache** (forces recompilation)
   ```bash
   rm -rf ~/.lplb/cache/
   ```

3. **Test kernel changes**
   ```bash
   pytest tests/test_solve.py -v
   ```

Note: CUDA kernels are compiled at runtime via NVRTC. See [Runtime Compilation and Caching](#6.3) for details.

### Updating Dependencies

To update the cuSolverDx library:

```bash
# Download new version
bash download-mathdx.sh

# Verify resources are updated
ls -la lplb/resources/mathdx/
```

---

## Code Style Reference

### Python Style Summary

```python
# Type annotations required on all functions
def solve_probs(
    self,
    workload: torch.Tensor,
    global_workload: torch.Tensor | None = None,
) -> torch.Tensor:
    """Function docstring with double quotes."""
    # Single quotes for strings
    cache_key = f'kernel_{self.group_size}_{self.num_redundants}'
    
    # Line length: 100 characters max
    result = some_function(
        param1=value1,
        param2=value2,
    )
    
    return result
```

### C++ Style Summary

```cpp
// 2-space indentation
void kernel_wrapper(
  torch::Tensor input,
  torch::Tensor output,
  int64_t size
) {
  // Function body
  auto data = input.data_ptr<float>();
  launch_kernel<<<blocks, threads>>>(data, size);
}
```

**Sources**: [.editorconfig:1-48](), [pyproject.toml:70-73]()

---

## Continuous Integration

While not explicitly configured in the provided files, the pre-commit hooks ensure that:

1. **All commits** pass formatting and linting checks
2. **Python syntax** is valid (via `check-ast`)
3. **C++/CUDA code** is formatted consistently
4. **No debug statements** are committed
5. **File integrity** is maintained

To simulate CI locally:
```bash
# Run all hooks as they would in CI
pre-commit run --all-files

# Check types
mypy lplb/

# Run tests
pytest tests/ -v
```

**Sources**: [.pre-commit-config.yaml:1-60]()

---

## Performance Considerations

### Development vs Production Builds

Development builds include debugging symbols and are not optimized:

```bash
# Development: editable install
pip install -e ".[dev]"

# Production: optimized install
pip install .
```

### Kernel Compilation Caching

During development, CUDA kernels are cached in `~/.lplb/cache/`. Clear this cache when modifying kernel templates:

```bash
# Force recompilation of all kernels
rm -rf ~/.lplb/cache/
```

For more details on kernel caching and runtime compilation, see [Runtime Compilation and Caching](#6.3).

---

## Additional Resources

For more detailed information on specific development topics:

- **Environment setup**: See [Development Environment Setup](#7.1)
- **Code quality details**: See [Code Quality Standards](#7.2)  
- **Testing procedures**: See [Testing](#7.3)
- **Build system**: See [Build System](#6)
- **Architecture details**: See [System Architecture](#5)

---

