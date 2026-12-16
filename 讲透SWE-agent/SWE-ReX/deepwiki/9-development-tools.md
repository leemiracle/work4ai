<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 9 Development Tools · fetched 2026-12-02 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the development tooling and code quality infrastructure used in the SWE-ReX project. It covers the pre-commit hooks, linting and formatting tools, and their configurations. For information about testing infrastructure and test fixtures, see [Testing Infrastructure](#8).

## Overview

SWE-ReX uses a suite of automated development tools to maintain code quality, consistency, and correctness across the codebase. These tools are integrated into the development workflow through pre-commit hooks and configured via `pyproject.toml`. The toolchain includes:

- **Spell checking** via `typos`
- **Linting and formatting** via `ruff`
- **JavaScript/CSS formatting** via `prettier`
- **Test configuration** via `pytest`

All tools are automatically executed on every commit through the pre-commit framework, with additional CI integration via pre-commit.ci.

Sources: [.pre-commit-config.yaml:1-28](), [pyproject.toml:94-253]()

## Development Workflow

```mermaid
graph TB
    Dev["Developer<br/>Makes Changes"]
    Stage["git add"]
    PreCommit["Pre-commit Hooks"]
    
    Typos["typos<br/>Spell Check"]
    Ruff["ruff<br/>Linter"]
    RuffFmt["ruff-format<br/>Formatter"]
    Prettier["prettier<br/>JS/CSS"]
    
    Fix["Auto-fix Applied"]
    Commit["git commit"]
    CI["pre-commit.ci<br/>Auto-updates"]
    
    Dev --> Stage
    Stage --> PreCommit
    PreCommit --> Typos
    PreCommit --> Ruff
    PreCommit --> RuffFmt
    PreCommit --> Prettier
    
    Typos --> Fix
    Ruff --> Fix
    RuffFmt --> Fix
    Prettier --> Fix
    
    Fix --> Commit
    Commit --> CI
    
    CI -.weekly.-> PreCommit
```

**Development Tool Execution Flow**

The pre-commit framework executes four hooks on every commit. The `typos` hook checks for spelling errors in Python, Markdown, reStructuredText, YAML, and TOML files. The `ruff` hook performs linting with automatic fixes, followed by `ruff-format` for code formatting. Finally, `prettier` formats JavaScript and CSS files. All hooks can apply automatic fixes, which the developer must then stage before committing.

Sources: [.pre-commit-config.yaml:1-28]()

## Pre-commit Configuration

### Hook Definitions

The pre-commit configuration file defines four hooks executed in sequence:

| Hook | Repository | Version | Purpose | File Patterns |
|------|-----------|---------|---------|---------------|
| `typos` | crate-ci/typos | v1 | Spell checking | `.py`, `.md`, `.rst`, `.yaml`, `.toml` |
| `ruff` | astral-sh/ruff-pre-commit | v0.13.2 | Python linting | `.py` (default) |
| `ruff-format` | astral-sh/ruff-pre-commit | v0.13.2 | Python formatting | `.py` (default) |
| `prettier` | pre-commit/mirrors-prettier | v4.0.0-alpha.8 | JS/CSS formatting | `.js`, `.css` |

Sources: [.pre-commit-config.yaml:5-26]()

### Typos Hook

The `typos` hook performs spell checking across multiple file types. It is configured with:

```yaml
- id: typos
  files: \.(py|md|rst|yaml|toml)
  exclude: pyproject.toml
```

The hook checks Python source files, documentation (Markdown and reStructuredText), and configuration files (YAML and TOML). It explicitly excludes `pyproject.toml` to avoid false positives in dependency names and technical identifiers.

Custom dictionary extensions are defined in `pyproject.toml`:
- **Identifier extensions**: `ACI` is allowed (not corrected)
- **Word extensions**: `aci` is allowed (not corrected)

Sources: [.pre-commit-config.yaml:5-10](), [pyproject.toml:246-252]()

### Ruff Hooks

Two ruff hooks execute sequentially:

1. **ruff** (linter): Executes with `--fix` flag to automatically fix violations
2. **ruff-format** (formatter): Applies code formatting

```yaml
- id: ruff
  args: ["--fix"]
- id: ruff-format
```

Both hooks use configuration from `[tool.ruff]` in `pyproject.toml`. The linter runs first to fix code issues, followed by the formatter to ensure consistent style.

Sources: [.pre-commit-config.yaml:12-19]()

### Prettier Hook

The `prettier` hook formats JavaScript and CSS files:

```yaml
- id: prettier
  types_or: ["javascript", "css"]
```

This hook ensures consistent formatting for frontend assets if present in the codebase.

Sources: [.pre-commit-config.yaml:21-25]()

### Global Exclusions

The pre-commit configuration globally excludes test data:

```yaml
exclude: ^tests/test_data/
```

This prevents hooks from modifying or checking test fixtures, which may intentionally contain malformed or unusual code.

Sources: [.pre-commit-config.yaml:27]()

### CI Integration

The configuration includes CI integration settings:

```yaml
ci:
  autoupdate_commit_msg: "chore: update pre-commit hooks"
```

The pre-commit.ci service automatically updates hook versions weekly and creates pull requests with the configured commit message.

Sources: [.pre-commit-config.yaml:1-2]()

## Ruff Configuration

```mermaid
graph TB
    subgraph "Ruff Components"
        RuffLint["[tool.ruff.lint]<br/>Rule Selection"]
        RuffFmt["[tool.ruff.format]<br/>Style Configuration"]
        RuffCore["[tool.ruff]<br/>Core Settings"]
    end
    
    subgraph "Core Settings"
        LineLen["line-length: 120"]
        Target["target-version: py310"]
        Exclude["exclude: list<br/>38 directories"]
    end
    
    subgraph "Lint Rules"
        Selected["select: list<br/>~50 rules"]
        Ignored["ignore: list<br/>8 rules"]
        Fixable["fixable: ALL"]
    end
    
    subgraph "Format Style"
        Quotes["quote-style: double"]
        Indent["indent-style: space"]
        Comma["skip-magic-trailing-comma: false"]
    end
    
    RuffCore --> LineLen
    RuffCore --> Target
    RuffCore --> Exclude
    
    RuffLint --> Selected
    RuffLint --> Ignored
    RuffLint --> Fixable
    
    RuffFmt --> Quotes
    RuffFmt --> Indent
    RuffFmt --> Comma
```

**Ruff Configuration Structure**

Ruff configuration is organized into three sections in `pyproject.toml`: core settings apply to both linting and formatting, lint-specific rules control code quality checks, and format-specific settings define code style.

Sources: [pyproject.toml:106-244]()

### Core Configuration

The core ruff settings define global parameters:

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | 120 | Maximum line length for both linting and formatting |
| `indent-width` | 4 | Spaces per indentation level |
| `target-version` | `py310` | Python 3.10 as minimum supported version |
| `exclude` | 38 directories | Directories to skip (build artifacts, venvs, etc.) |

Notable exclusions include standard directories (`.git`, `.venv`, `build`, `dist`) and project-specific paths (`tests/test_data`, `config/commands`).

Sources: [pyproject.toml:106-144]()

### Lint Rule Selection

Ruff enables approximately 50 linting rules across multiple categories:

```mermaid
graph LR
    subgraph "Error Detection"
        E["E: pycodestyle errors"]
        PLE["PLE: pylint errors"]
        F["F: pyflakes"]
    end
    
    subgraph "Code Quality"
        I["I: isort"]
        UP["UP: pyupgrade"]
        C["C: comprehensions"]
        B["B: bugbear"]
    end
    
    subgraph "Style & Best Practices"
        EM["EM: error messages"]
        RET["RET: return"]
        PT["PT: pytest"]
        PTH["PTH: use pathlib"]
        RUF["RUF: ruff-specific"]
    end
    
    E -.example.-> E713["E713: not in"]
    E -.example.-> E714["E714: is not"]
    E -.example.-> E711["E711: compare with None"]
    
    F -.example.-> F821["F821: undefined name"]
    F -.example.-> F401["F401: unused import"]
    F -.example.-> F841["F841: unused variable"]
    
    UP -.example.-> UP_ALL["Modern Python syntax"]
```

**Ruff Lint Rule Categories**

The selected rules span error detection (pycodestyle, pylint, pyflakes), code quality improvements (isort, pyupgrade, comprehensions, bugbear), and style enforcement (error messages, return statements, pytest patterns, pathlib usage). Each category includes specific rules that either catch bugs or enforce best practices.

Sources: [pyproject.toml:146-210]()

#### Key Rule Categories

**Error Detection (E, PLE, F):**
- `E713`, `E714`, `E711`: Comparison style enforcement
- `F821`, `F822`: Undefined name detection
- `F401`: Unused import removal
- `F841`: Unused variable detection
- `F901`: `raise NotImplemented` → `raise NotImplementedError`

**Code Quality (I, UP, C, B):**
- `I001`, `I002`: Import sorting and required imports
- `UP`: Python version upgrades (all pyupgrade rules)
- `C401-C405`: Unnecessary comprehensions
- `B006`: Mutable default arguments
- `B007`: Unused loop variables

**Style & Best Practices (EM, RET, PT, PTH, RUF):**
- `EM`: Error message formatting
- `RET`: Return statement patterns (partially ignored)
- `PT`: pytest best practices
- `PTH100-PTH205`: Prefer `pathlib` over `os.path`
- `RUF019`: Unnecessary key checks in dicts

Sources: [pyproject.toml:151-210]()

#### Ignored Rules

Eight rules are explicitly ignored:

| Rule | Category | Reason |
|------|----------|--------|
| `RET505`, `RET506`, `RET507` | return | Cannot auto-fix |
| `E501` | pycodestyle | Line length handled separately |
| `E402` | pycodestyle | Import ordering flexible |
| `E722` | pycodestyle | Bare except allowed |
| `E741` | pycodestyle | Ambiguous symbols allowed |
| `PT011`, `PT018` | pytest | Pytest-specific patterns |

Sources: [pyproject.toml:211-224]()

### Format Configuration

Ruff's formatter follows Black-compatible style:

```python
# From tool.ruff.format configuration
quote-style = "double"           # Use " not '
indent-style = "space"           # Spaces not tabs
skip-magic-trailing-comma = false  # Respect trailing commas
line-ending = "auto"             # Detect from file
```

The formatter preserves "magic trailing commas" - when a trailing comma is present, ruff will expand the structure across multiple lines. This allows developers to control formatting by adding/removing trailing commas.

Sources: [pyproject.toml:233-244]()

### Fixable Rules

All enabled rules are fixable:

```toml
fixable = ["ALL"]
unfixable = []
```

This allows `ruff --fix` to automatically correct all violations. The pre-commit hook uses this flag to apply fixes during commit.

Sources: [pyproject.toml:227-228]()

### Dummy Variable Pattern

Ruff allows unused variables with specific naming patterns:

```toml
dummy-variable-rgx = "^(_+|(_+[a-zA-Z0-9_]*[a-zA-Z0-9]+?))$"
```

This regex permits:
- Any number of underscores: `_`, `__`, `___`
- Underscore prefix with meaningful name: `_unused`, `__context`

Sources: [pyproject.toml:231]()

## Pytest Configuration

```mermaid
graph TB
    subgraph "pytest.ini_options"
        Markers["markers<br/>slow, cloud"]
        TestPaths["testpaths<br/>tests/"]
        AsyncIO["asyncio_mode: auto<br/>asyncio scope: function"]
        XFail["xfail_strict: false"]
    end
    
    subgraph "Test Organization"
        SlowTest["@pytest.mark.slow<br/>Expensive tests"]
        CloudTest["@pytest.mark.cloud<br/>Modal/Fargate tests"]
    end
    
    subgraph "Execution"
        RunAll["pytest"]
        SkipSlow["pytest -m 'not slow'"]
        OnlyCloud["pytest -m 'cloud'"]
    end
    
    Markers --> SlowTest
    Markers --> CloudTest
    
    SlowTest --> RunAll
    SlowTest --> SkipSlow
    
    CloudTest --> RunAll
    CloudTest --> OnlyCloud
```

**Pytest Configuration and Markers**

The pytest configuration defines two custom markers (`slow` and `cloud`) that allow selective test execution. Tests marked as `slow` can be skipped during rapid development, while `cloud` tests can be run separately for cloud infrastructure validation.

Sources: [pyproject.toml:94-104]()

### Test Markers

Two custom markers are defined:

```toml
markers = [
    "slow: marks tests as slow (deselect with '-m \"not slow\"')",
    "cloud: mark tests for modal/fargate/etc.",
]
```

Usage examples:
- Run all tests: `pytest`
- Skip slow tests: `pytest -m "not slow"`
- Run only cloud tests: `pytest -m "cloud"`
- Skip both slow and cloud: `pytest -m "not slow and not cloud"`

Sources: [pyproject.toml:95-97]()

### Test Discovery

```toml
testpaths = ["tests"]
```

Pytest searches for tests only in the `tests/` directory, avoiding accidental test discovery in source code or documentation.

Sources: [pyproject.toml:99-101]()

### Async Configuration

Asyncio tests are configured with:

```toml
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
```

- `auto` mode automatically detects and runs async test functions
- `function` scope creates a new event loop for each test function, ensuring isolation

These settings support the async HTTP testing in [Remote Runtime](#3.2) tests.

Sources: [pyproject.toml:103-104]()

### XFail Behavior

```toml
xfail_strict = false
```

When `xfail_strict` is false, tests marked with `@pytest.mark.xfail` that unexpectedly pass do not fail the test suite. This allows tracking known issues without blocking CI.

Sources: [pyproject.toml:102]()

## Tool Integration Map

```mermaid
graph TB
    subgraph "Entry Points"
        DevInstall["pip install -e '.[dev]'"]
        PreCommitInstall["pre-commit install"]
        ManualRun["ruff check .<br/>ruff format ."]
    end
    
    subgraph "Configuration Files"
        PyProject["pyproject.toml"]
        PreCommit[".pre-commit-config.yaml"]
    end
    
    subgraph "Tool Execution"
        Typos["typos"]
        Ruff["ruff"]
        Prettier["prettier"]
        Pytest["pytest"]
    end
    
    subgraph "Configuration Sections"
        ToolRuff["[tool.ruff]<br/>[tool.ruff.lint]<br/>[tool.ruff.format]"]
        ToolTypos["[tool.typos]"]
        ToolPytest["[tool.pytest.ini_options]"]
        Repos["repos: list"]
    end
    
    DevInstall -.installs.-> Typos
    DevInstall -.installs.-> Ruff
    DevInstall -.installs.-> Prettier
    DevInstall -.installs.-> Pytest
    
    PreCommitInstall --> PreCommit
    PreCommit --> Repos
    Repos -.configures.-> Typos
    Repos -.configures.-> Ruff
    Repos -.configures.-> Prettier
    
    PyProject --> ToolRuff
    PyProject --> ToolTypos
    PyProject --> ToolPytest
    
    ToolRuff -.configures.-> Ruff
    ToolTypos -.configures.-> Typos
    ToolPytest -.configures.-> Pytest
    
    ManualRun --> Ruff
```

**Development Tool Integration**

Development tools are installed via the `[project.optional-dependencies]` dev group and configured through two files: `.pre-commit-config.yaml` defines hook execution, while `pyproject.toml` contains tool-specific settings. Developers can run tools manually or through pre-commit hooks.

Sources: [pyproject.toml:44-59](), [.pre-commit-config.yaml:1-28]()

## Dev Dependency Management

The `[project.optional-dependencies]` section defines development dependencies:

```toml
[project.optional-dependencies]
dev = [
    "mike",                      # Documentation versioning
    "mkdocs-material",           # Documentation theme
    "mkdocs-glightbox",          # Image lightbox
    "mkdocs-include-markdown-plugin",
    "mkdocstrings[python]>=0.18",  # API documentation
    "pytest",                    # Testing framework
    "pytest-cov",                # Coverage reporting
    "pre-commit",                # Pre-commit hooks
    "pytest-asyncio",            # Async test support
    "griffe-pydantic",           # Pydantic model docs
    "swe-rex[modal]",            # Include Modal support
    "swe-rex[fargate]",          # Include Fargate support
    "swe-rex[daytona]",          # Include Daytona support
]
```

The dev dependencies include:
1. **Documentation tools**: MkDocs with Material theme and plugins
2. **Testing tools**: pytest with coverage and async support
3. **Code quality**: pre-commit framework
4. **All optional features**: Modal, Fargate, and Daytona integrations

Installing with `pip install -e ".[dev]"` provides the complete development environment including all cloud platform integrations.

Sources: [pyproject.toml:44-59]()

## Summary

The development tool infrastructure in SWE-ReX provides automated code quality enforcement through three primary mechanisms:

1. **Pre-commit hooks** execute typos, ruff, and prettier on every commit with automatic fixing
2. **Ruff configuration** enables ~50 lint rules covering error detection, code quality, and style enforcement with 120-character line length
3. **Pytest configuration** organizes tests with `slow` and `cloud` markers for selective execution

All tools are configured centrally in `pyproject.toml` and `.pre-commit-config.yaml`, with CI integration through pre-commit.ci for automatic version updates. Developers install the complete toolchain via `pip install -e ".[dev]"`.

Sources: [.pre-commit-config.yaml:1-28](), [pyproject.toml:44-253]()

---

