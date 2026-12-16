<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 11 Developer Guide · fetched 2026-11-12 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install.yaml](.github/workflows/install.yaml)
- [.github/workflows/linting.yaml](.github/workflows/linting.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wheels.yaml](.github/workflows/wheels.yaml)
- [beancount/core/account_test.py](beancount/core/account_test.py)
- [beancount/ops/documents_test.py](beancount/ops/documents_test.py)
- [beancount/ops/pad_test.py](beancount/ops/pad_test.py)
- [beancount/ops/validation_test.py](beancount/ops/validation_test.py)
- [beancount/parser/parser_test.py](beancount/parser/parser_test.py)
- [beancount/scripts/format.py](beancount/scripts/format.py)
- [beancount/scripts/format_test.py](beancount/scripts/format_test.py)
- [beancount/tools/treeify_test.py](beancount/tools/treeify_test.py)
- [beancount/utils/encryption.py](beancount/utils/encryption.py)
- [beancount/utils/encryption_test.py](beancount/utils/encryption_test.py)
- [beancount/utils/file_utils.py](beancount/utils/file_utils.py)
- [beancount/utils/file_utils_test.py](beancount/utils/file_utils_test.py)
- [beancount/utils/test_utils.py](beancount/utils/test_utils.py)
- [beancount/utils/test_utils_test.py](beancount/utils/test_utils_test.py)
- [experiments/docs/framedocs.py](experiments/docs/framedocs.py)

</details>



## Purpose and Scope

This document provides essential information for developers who want to contribute to Beancount or build it from source. It covers development environment setup, testing practices, code quality standards, and the CI/CD infrastructure. For detailed information about specific testing utilities and fixtures, see [Testing Infrastructure](#11.1). For comprehensive build system and CI/CD configuration details, see [Build System and CI/CD](#11.2). For information about future development plans and contribution opportunities, see [Future Development and Roadmap](#11.3).

---

## Development Environment Setup

### Python Version Requirements

Beancount supports Python 3.9 through 3.14. The CI system tests against all these versions to ensure compatibility.

| Python Version | Status |
|---------------|--------|
| 3.9 | Minimum supported version |
| 3.10 - 3.13 | Fully supported |
| 3.14 | Supported (including prereleases) |

### Required Build Dependencies

Building Beancount from source requires:

1. **Python build tools**: `meson-python`, `ninja`, `pytest`
2. **Parser generation tools**: Bison and Flex
3. **C compiler**: Platform-dependent (MSVC on Windows, GCC/Clang on Unix)

Platform-specific setup is handled automatically by the CI workflows but requires manual configuration for local development:

**Windows**: Install MSYS2 and add `C:\msys64\usr\bin` to PATH. Install Bison and Flex via `pacman --noconfirm -S bison flex`.

**macOS**: Install Bison via Homebrew (`brew install bison`) and add `/opt/homebrew/opt/bison/bin` to PATH.

**Linux**: Bison and Flex must be compiled from source on older distributions. Modern distributions typically have suitable versions in their package managers.

### Building from Source

```bash
# Install build dependencies
python -m pip install meson-python ninja pytest

# Build in editable mode with tests enabled
python -m pip install -v --no-build-isolation \
  -Cbuild-dir=build \
  -Csetup-args=-Dtests=enabled \
  -e .

# Run Python tests
pytest beancount

# Run native C tests
meson test -C build/
```

**Sources**: [.github/workflows/tests.yaml:45-49](), [.github/workflows/install.yaml:16-21]()

---

## Testing Framework

### Test Organization

Beancount uses pytest as its primary test runner. Test files follow the naming convention `*_test.py` and are distributed throughout the codebase alongside the modules they test.

```mermaid
graph TB
    subgraph "Test Execution"
        pytest["pytest<br/>Test Runner"]
        testutils["test_utils.py<br/>Testing Utilities"]
        mesontest["meson test<br/>Native Tests"]
    end
    
    subgraph "Test Types"
        unittests["Unit Tests<br/>*_test.py files"]
        doctests["Docstring Tests<br/>@parse_doc decorator"]
        nativetests["C Extension Tests<br/>Native test suite"]
    end
    
    subgraph "Test Utilities"
        tempdir["tempdir()<br/>Temporary directories"]
        docfile["@docfile<br/>File-based tests"]
        capture["capture()<br/>Output capture"]
        assertlines["assertLines()<br/>Custom assertions"]
    end
    
    pytest --> unittests
    pytest --> doctests
    testutils --> tempdir
    testutils --> docfile
    testutils --> capture
    testutils --> assertlines
    unittests --> testutils
    doctests --> testutils
    mesontest --> nativetests
```

**Test Execution Flow**

**Sources**: [beancount/utils/test_utils.py:1-437](), [.github/workflows/tests.yaml:45-49]()

### Key Testing Utilities

The `test_utils.py` module provides essential testing infrastructure:

| Utility | Purpose | Usage Example |
|---------|---------|---------------|
| `tempdir()` | Create temporary directories | Context manager for temporary file operations |
| `@docfile` | Write docstring to temp file | Decorator for file-based tests |
| `capture()` | Capture stdout/stderr | Context manager for output testing |
| `TestCase.assertLines()` | Compare text ignoring whitespace | Custom assertion for formatted output |
| `create_temporary_files()` | Setup test file hierarchies | Initialize complex test directory structures |
| `find_repository_root()` | Locate project root | Helper for path resolution in tests |

**Sources**: [beancount/utils/test_utils.py:84-223]()

### Running Tests Locally

```bash
# Run all Python tests
pytest beancount

# Run specific test file
pytest beancount/parser/parser_test.py

# Run tests with verbose output
pytest -v beancount

# Run C extension tests
meson test -C build/
```

For comprehensive testing infrastructure details, including custom test fixtures and assertion helpers, see [Testing Infrastructure](#11.1).

**Sources**: [.github/workflows/tests.yaml:47-49]()

---

## Code Quality Standards

### Linting with ruff

Beancount uses `ruff` for fast Python linting. The linting configuration enforces code style consistency across the codebase.

```bash
# Install ruff
pip install ruff

# Run linter
make lint
```

### Type Checking with mypy

Static type checking is performed using `mypy` to catch type errors before runtime:

```bash
# Install mypy and type stubs
uv pip install -r ./pyproject.toml --extra types --system

# Run type checker
uv run --with mypy --with types-python-dateutil --with types-regex mypy .
```

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        code["Source Code<br/>*.py files"]
        ruff["ruff<br/>Linting"]
        mypy["mypy<br/>Type Checking"]
        ci["GitHub Actions<br/>linting.yaml"]
    end
    
    code --> ruff
    code --> mypy
    ruff --> ci
    mypy --> ci
    
    subgraph "Quality Checks"
        style["Code Style"]
        types["Type Safety"]
        imports["Import Order"]
    end
    
    ruff -.enforces.-> style
    ruff -.enforces.-> imports
    mypy -.enforces.-> types
```

**Code Quality Enforcement**

**Sources**: [.github/workflows/linting.yaml:1-32]()

### Code Style Guidelines

- **Formatting**: The `bean-format` tool automatically aligns Beancount ledger files but is not used for Python code formatting
- **Line length**: Follow PEP 8 guidelines as enforced by ruff
- **Imports**: Standard library, third-party, and local imports should be organized properly
- **Type hints**: New code should include type annotations where appropriate

**Sources**: [beancount/scripts/format.py:1-249]()

---

## CI/CD Infrastructure

### GitHub Actions Workflows

Beancount uses four main GitHub Actions workflows to ensure code quality and automate releases:

```mermaid
graph TB
    subgraph "Trigger Events"
        push["git push"]
        pr["Pull Request"]
        tag["Tag Push<br/>X.Y.Z"]
        manual["workflow_dispatch"]
    end
    
    subgraph "Workflows"
        tests["tests.yaml<br/>Multi-platform Testing"]
        lint["linting.yaml<br/>Code Quality"]
        wheels["wheels.yaml<br/>Build Wheels"]
        install["install.yaml<br/>Installation Tests"]
    end
    
    subgraph "Test Matrix"
        os["3 OS<br/>Ubuntu/Windows/macOS"]
        python["6 Python versions<br/>3.9-3.14"]
        matrix["18 combinations"]
    end
    
    subgraph "Outputs"
        testresults["Test Results"]
        artifacts["Build Artifacts<br/>*.whl, *.tar.gz"]
        pypi["PyPI<br/>Published Package"]
    end
    
    push --> tests
    push --> lint
    pr --> tests
    pr --> lint
    tag --> wheels
    manual --> wheels
    
    tests --> os
    tests --> python
    os --> matrix
    python --> matrix
    matrix --> testresults
    
    lint --> testresults
    wheels --> artifacts
    artifacts --> pypi
    install --> testresults
```

**CI/CD Pipeline Architecture**

**Sources**: [.github/workflows/tests.yaml:1-50](), [.github/workflows/wheels.yaml:1-110](), [.github/workflows/linting.yaml:1-32](), [.github/workflows/install.yaml:1-38]()

### Testing Workflow (`tests.yaml`)

The main testing workflow runs on every push and pull request, testing across:

- **Operating Systems**: Ubuntu, Windows, macOS
- **Python Versions**: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14
- **Total Combinations**: 18 platform/version combinations

Platform-specific setup steps ensure Bison and Flex are available:

| Platform | Setup Method | Key Steps |
|----------|--------------|-----------|
| Ubuntu | Native packages | Pre-installed in GitHub runners |
| Windows | MSYS2 + pacman | Add `C:\msys64\usr\bin` to PATH, install via pacman |
| macOS | Homebrew | Install Bison, add `/opt/homebrew/opt/bison/bin` to PATH |

**Sources**: [.github/workflows/tests.yaml:8-50]()

### Wheel Building Workflow (`wheels.yaml`)

The wheel building workflow uses `cibuildwheel` to create platform-specific binary distributions:

- **Trigger**: Tag pushes matching `X.Y.Z` pattern
- **Architectures**: x86_64, aarch64 (Linux), x86_64, arm64 (macOS), AMD64, x86, ARM64 (Windows)
- **Workflow Steps**:
  1. Build wheels for each platform/architecture combination
  2. Build source distribution (sdist)
  3. Upload artifacts
  4. Publish to PyPI (on tag push only)

**Sources**: [.github/workflows/wheels.yaml:14-109]()

### Linting Workflow (`linting.yaml`)

Runs on every push and pull request to enforce code quality:

- **ruff**: Fast Python linter for style and import checks
- **mypy**: Static type checker with comprehensive type stub support

**Sources**: [.github/workflows/linting.yaml:8-31]()

### Installation Testing Workflow (`install.yaml`)

Validates that Beancount can be installed correctly:

- **From source**: Direct `pip install .`
- **From sdist**: Build sdist then install from tarball
- **Verification**: Test that command-line tools (`bean-check`, `bean-doctor`, `bean-example`, `bean-format`) are available

**Sources**: [.github/workflows/install.yaml:8-37]()

For detailed CI/CD configuration and wheel building specifics, see [Build System and CI/CD](#11.2).

---

## Build System Architecture

Beancount uses Meson as its build system, which coordinates:

1. **C Extension Compilation**: The parser is implemented in C using Flex/Bison
2. **Python Package Building**: Standard Python package structure with editable installs
3. **Test Execution**: Both Python (pytest) and native (Meson test) test suites

```mermaid
graph TB
    subgraph "Source Files"
        lexer["lexer.l<br/>Flex Lexer"]
        grammar["grammar.y<br/>Bison Grammar"]
        csource["*.c<br/>C Implementation"]
        pysource["*.py<br/>Python Source"]
    end
    
    subgraph "Build Tools"
        flex["Flex"]
        bison["Bison"]
        meson["Meson"]
        ninja["Ninja"]
        compiler["C Compiler<br/>MSVC/GCC/Clang"]
    end
    
    subgraph "Build Outputs"
        lexerc["lex.yy.c"]
        parserc["grammar.tab.c"]
        extension["_parser.so/.pyd<br/>C Extension"]
        package["beancount<br/>Python Package"]
    end
    
    lexer --> flex
    grammar --> bison
    flex --> lexerc
    bison --> parserc
    lexerc --> compiler
    parserc --> compiler
    csource --> compiler
    
    meson --> ninja
    ninja --> compiler
    compiler --> extension
    
    pysource --> package
    extension --> package
```

**Build System Data Flow**

**Sources**: [.github/workflows/tests.yaml:45-46](), [.github/workflows/wheels.yaml:59-73]()

### Key Build Commands

```bash
# Configure and build
python -m pip install -v --no-build-isolation \
  -Cbuild-dir=build \
  -Csetup-args=-Dtests=enabled \
  -e .

# Run tests through Meson
meson test -C build/
```

For comprehensive build system documentation, including Meson configuration and platform-specific setup, see [Build System and CI/CD](#11.2).

**Sources**: [.github/workflows/tests.yaml:46]()

---

## Contributing Guidelines

### Contribution Process

1. **Fork and Clone**: Fork the repository and create a feature branch
2. **Develop**: Write code following the style guidelines
3. **Test**: Ensure all tests pass locally using pytest
4. **Lint**: Run ruff and mypy to check code quality
5. **Submit PR**: Create a pull request with a clear description

### Test Requirements

All new features and bug fixes should include tests:

- **Unit tests**: For individual functions and classes
- **Integration tests**: For interactions between components
- **Documentation tests**: Using `@parse_doc` decorator for Beancount syntax examples

Example test using `test_utils`:

```python
from beancount.utils import test_utils
from beancount.parser import parser

class TestMyFeature(test_utils.TestCase):
    @test_utils.docfile
    def test_new_feature(self, filename):
        """
        2024-01-01 open Assets:Test
        """
        entries, errors, _ = parser.parse_file(filename)
        self.assertFalse(errors)
        self.assertEqual(1, len(entries))
```

**Sources**: [beancount/utils/test_utils.py:192-223](), [beancount/parser/parser_test.py:42-71]()

### Documentation Requirements

- **Docstrings**: All public functions and classes must have docstrings
- **Type hints**: New code should include type annotations
- **Comments**: Complex logic should be explained with inline comments

### Pull Request Guidelines

- **Clear description**: Explain what the change does and why
- **Issue reference**: Link to relevant GitHub issues
- **Test evidence**: Describe what tests were added or modified
- **Breaking changes**: Clearly document any API changes

For information about ongoing development priorities and contribution opportunities, see [Future Development and Roadmap](#11.3).

---

## Development Workflow Diagram

```mermaid
graph TB
    subgraph "Local Development"
        clone["Clone Repository"]
        branch["Create Branch"]
        develop["Write Code"]
        localtest["Run Tests Locally<br/>pytest beancount"]
        locallint["Run Linters<br/>ruff, mypy"]
    end
    
    subgraph "Pull Request"
        commit["Commit Changes"]
        push["Push to Fork"]
        pr["Create PR"]
    end
    
    subgraph "CI Validation"
        citests["tests.yaml<br/>18 platform/version combos"]
        cilint["linting.yaml<br/>ruff + mypy"]
        ciinstall["install.yaml<br/>Installation tests"]
    end
    
    subgraph "Review and Merge"
        review["Code Review"]
        merge["Merge to Main"]
        release["Tag Release<br/>X.Y.Z"]
    end
    
    subgraph "Release"
        buildwheels["wheels.yaml<br/>Build Distributions"]
        publishpypi["Publish to PyPI"]
    end
    
    clone --> branch
    branch --> develop
    develop --> localtest
    localtest --> locallint
    locallint --> commit
    commit --> push
    push --> pr
    
    pr --> citests
    pr --> cilint
    pr --> ciinstall
    
    citests --> review
    cilint --> review
    ciinstall --> review
    
    review --> merge
    merge --> release
    release --> buildwheels
    buildwheels --> publishpypi
```

**Complete Development and Release Workflow**

**Sources**: [.github/workflows/tests.yaml:1-50](), [.github/workflows/wheels.yaml:1-110](), [.github/workflows/linting.yaml:1-32]()

---

## Key Testing Patterns

### File-Based Tests with `@docfile`

The `@docfile` decorator writes the test function's docstring to a temporary file, useful for testing file parsing:

```python
@test_utils.docfile
def test_parse_ledger(self, filename):
    """
    2024-01-01 open Assets:Cash
    
    2024-01-15 * "Test transaction"
      Assets:Cash    100.00 USD
      Income:Test   -100.00 USD
    """
    entries, errors, _ = parser.parse_file(filename)
    # assertions here
```

**Sources**: [beancount/utils/test_utils.py:192-223](), [beancount/scripts/format_test.py:12-56]()

### Temporary Directory Management

The `tempdir()` context manager automatically creates and cleans up temporary directories:

```python
with test_utils.tempdir() as tmpdir:
    test_file = path.join(tmpdir, "test.beancount")
    # Use tmpdir for test operations
    # Automatically deleted on exit
```

**Sources**: [beancount/utils/test_utils.py:98-115]()

### Output Capture

The `capture()` utility captures stdout/stderr for testing command-line tools:

```python
with test_utils.capture() as output:
    print("Test output")
self.assertEqual("Test output\n", output.getvalue())
```

**Sources**: [beancount/utils/test_utils.py:144-158]()

### Complex File Hierarchies

The `create_temporary_files()` function sets up entire directory structures from a dictionary:

```python
test_utils.create_temporary_files(
    tmpdir,
    {
        "main.beancount": """
            include "sub/included.beancount"
            2024-01-01 open Assets:Cash
        """,
        "sub/included.beancount": """
            2024-01-01 open Income:Test
        """
    }
)
```

**Sources**: [beancount/utils/test_utils.py:117-141](), [beancount/utils/test_utils_test.py:25-62]()

For comprehensive documentation of all testing utilities and best practices, see [Testing Infrastructure](#11.1).

---

## Related Documentation

- **[Testing Infrastructure](#11.1)**: Detailed documentation of test_utils.py, pytest configuration, test fixtures, and testing best practices
- **[Build System and CI/CD](#11.2)**: In-depth coverage of Meson build configuration, Bison/Flex integration, GitHub Actions workflows, and wheel building
- **[Future Development and Roadmap](#11.3)**: Planned features, migration plans, C++ rewrite considerations, and areas where contributions are needed

---

