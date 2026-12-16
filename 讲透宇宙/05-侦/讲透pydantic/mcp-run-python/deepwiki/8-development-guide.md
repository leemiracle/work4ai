<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/mcp-run-python · page 8 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [build/build.py](build/build.py)

</details>



This page guides contributors through the development workflow for `mcp-run-python`, covering setup, build processes, testing, and quality assurance tooling. For architectural concepts and system design, see [Architecture](#5). For API implementation details, see [Core Components](#6).

## Development Environment Setup

The project requires three core tools:

| Tool | Purpose | Installation Check |
|------|---------|-------------------|
| **uv** | Python package management and task execution | `uv --version` |
| **deno** | TypeScript runtime and tooling | `deno --version` |
| **pre-commit** | Git hook framework for automated quality checks | `pre-commit -V` |

The `make install` target orchestrates the complete setup:

```bash
uv sync --frozen          # Install Python dependencies
pre-commit install --install-hooks  # Install git hooks
```

Sources: [Makefile:4-18]()

### Dependency Management

Python dependencies are managed via `pyproject.toml` with `uv` as the package manager. The project uses a frozen lockfile strategy (`UV_FROZEN=1` in CI) to ensure reproducible builds across environments.

TypeScript dependencies are managed through Deno's `deno.jsonc` with a `deno.lock` file for version pinning.

Sources: [.github/workflows/ci.yml:13]()

## Development Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        Edit["Edit Python/TypeScript files"]
        RunMake["make all"]
    end
    
    subgraph "Automated Checks"
        Build["make build<br/>build.py"]
        Format["make format<br/>ruff, deno fmt"]
        Typecheck["make typecheck<br/>basedpyright, deno check"]
        Test["make test<br/>pytest + coverage"]
    end
    
    subgraph "Pre-commit Hooks"
        PreCommit["pre-commit run"]
        FormatHook["format-ts, format-py"]
        LintHook["lint-ts, lint-py"]
        TypecheckHook["typecheck-ts, typecheck-py"]
    end
    
    subgraph "CI Pipeline"
        LintJob["lint job"]
        TestJob["test job (matrix)"]
        CoverageJob["coverage job"]
        ReleaseJob["release job"]
    end
    
    Edit --> RunMake
    RunMake --> Build
    Build --> Format
    Format --> Typecheck
    Typecheck --> Test
    
    Edit --> PreCommit
    PreCommit --> FormatHook
    FormatHook --> LintHook
    LintHook --> TypecheckHook
    
    PreCommit -.blocks commit.-> LintJob
    Test -.pushes to.-> TestJob
    TestJob --> CoverageJob
    CoverageJob --> ReleaseJob
```

**Diagram: Development Workflow and Quality Gates**

The standard development cycle:

1. **Edit code** - Modify Python or TypeScript files
2. **Run `make all`** - Executes format → typecheck → test pipeline
3. **Commit** - Pre-commit hooks run automatically, blocking commits that fail checks
4. **Push** - CI validates changes on multiple Python versions

Sources: [Makefile:64-65](), [.pre-commit-config.yaml:17-60]()

## Makefile Targets

The `Makefile` serves as the primary developer interface:

| Target | Command | Purpose |
|--------|---------|---------|
| `make install` | `uv sync`, `pre-commit install` | Initial setup |
| `make build` | `uv run build/build.py` | Generate `prepareEnvCode.ts` from `prepare_env.py` |
| `make format` | `ruff format`, `deno fmt` | Auto-format all code |
| `make lint` | `ruff check`, `deno lint` | Check for code issues |
| `make typecheck` | `basedpyright`, `deno check` | Validate type correctness |
| `make test` | `pytest`, `coverage` | Run test suite with coverage |
| `make all` | format + typecheck + test | Complete validation pipeline |

Sources: [Makefile:1-79]()

### Makefile Structure

```mermaid
graph LR
    subgraph "Utility Targets"
        CheckUV[".uv<br/>Check uv installed"]
        CheckDeno[".deno<br/>Check deno installed"]
        CheckPC[".pre-commit<br/>Check pre-commit installed"]
    end
    
    subgraph "Setup Targets"
        Install["install<br/>uv sync, pre-commit install"]
    end
    
    subgraph "Build Targets"
        Build["build<br/>uv run build/build.py"]
    end
    
    subgraph "Format Targets"
        FormatTS["format-ts<br/>deno task format"]
        FormatPy["format-py<br/>ruff format"]
        Format["format<br/>format-ts + format-py"]
    end
    
    subgraph "Lint Targets"
        LintTS["lint-ts<br/>deno task lint"]
        LintPy["lint-py<br/>ruff format --check, ruff check"]
        Lint["lint<br/>lint-ts + lint-py"]
    end
    
    subgraph "Typecheck Targets"
        TypecheckTS["typecheck-ts<br/>deno task typecheck"]
        TypecheckPy["typecheck-py<br/>basedpyright"]
        Typecheck["typecheck<br/>typecheck-ts + typecheck-py"]
    end
    
    subgraph "Test Targets"
        Test["test<br/>coverage run -m pytest"]
    end
    
    subgraph "Composite Targets"
        All["all<br/>format + typecheck + test"]
    end
    
    Install -.depends on.-> CheckUV
    Install -.depends on.-> CheckDeno
    Install -.depends on.-> CheckPC
    
    Format --> FormatTS
    Format --> FormatPy
    
    Lint --> LintTS
    Lint --> LintPy
    
    Typecheck --> TypecheckTS
    Typecheck --> TypecheckPy
    TypecheckTS -.depends on.-> Build
    
    Test -.depends on.-> Build
    
    All --> Format
    All --> Typecheck
    All --> Test
```

**Diagram: Makefile Target Dependency Graph**

Sources: [Makefile:1-79]()

## Build System

The build process converts Python code into TypeScript constants, enabling the Deno runtime to bootstrap Python environments without external file dependencies.

### Build Script Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "Makefile"
    participant BuildPy as "build/build.py"
    participant SrcFile as "build/prepare_env.py"
    participant DstFile as "deno/src/prepareEnvCode.ts"
    
    Dev->>Make: make build
    Make->>BuildPy: uv run build/build.py
    BuildPy->>SrcFile: read_text()
    SrcFile-->>BuildPy: Python code string
    BuildPy->>BuildPy: Escape backslashes<br/>python_code.replace('\\', '\\\\')
    BuildPy->>DstFile: Write TS module export
    DstFile-->>BuildPy: Success
    BuildPy-->>Make: "Successfully built {dst}"
    Make-->>Dev: Build complete
```

**Diagram: Build Script Execution Flow**

The `build/build.py` script performs three operations:

1. **Read** `build/prepare_env.py` - Python script for installing packages in Pyodide
2. **Escape** backslashes for JavaScript string literals
3. **Write** `mcp_run_python/deno/src/prepareEnvCode.ts` - TypeScript module exporting the Python code as a string constant

Sources: [build/build.py:1-26]()

### Generated File

The generated `prepareEnvCode.ts` exports a single constant:

```typescript
// DO NOT EDIT THIS FILE DIRECTLY, INSTEAD RUN "make build"
export const preparePythonCode = `...escaped Python code...`
```

This file is excluded from version control via `.gitignore` and must be regenerated after any modification to `build/prepare_env.py`.

Sources: [.gitignore:16](), [build/build.py:19-21]()

## Testing Infrastructure

The test suite uses `pytest` with strict coverage requirements:

```bash
uv run coverage run -m pytest -v
uv run coverage report
```

### Coverage Requirements

| Metric | Requirement | Enforcement Point |
|--------|-------------|-------------------|
| Minimum coverage | **95%** | CI coverage job |
| Coverage storage | `coverage/.coverage.py{version}` | Per-Python-version files |
| Combined coverage | `uvx coverage combine coverage` | Merges all version runs |

Sources: [Makefile:59-62](), [.github/workflows/ci.yml:59-82]()

### Test Execution Flow

```mermaid
graph TB
    subgraph "Local Testing"
        LocalTest["pytest -v<br/>Single Python version"]
        LocalCoverage["coverage report<br/>Immediate feedback"]
    end
    
    subgraph "CI Test Matrix"
        TestPy310["test py3.10"]
        TestPy311["test py3.11"]
        TestPy312["test py3.12"]
        TestPy313["test py3.13"]
        TestPy314["test py3.14"]
    end
    
    subgraph "Coverage Collection"
        Upload310["Upload .coverage.py3.10"]
        Upload311["Upload .coverage.py3.11"]
        Upload312["Upload .coverage.py3.12"]
        Upload313["Upload .coverage.py3.13"]
        Upload314["Upload .coverage.py3.14"]
    end
    
    subgraph "Coverage Job"
        Download["Download all artifacts"]
        Combine["coverage combine"]
        Report["coverage report --fail-under 95"]
    end
    
    LocalTest --> LocalCoverage
    
    TestPy310 --> Upload310
    TestPy311 --> Upload311
    TestPy312 --> Upload312
    TestPy313 --> Upload313
    TestPy314 --> Upload314
    
    Upload310 --> Download
    Upload311 --> Download
    Upload312 --> Download
    Upload313 --> Download
    Upload314 --> Download
    
    Download --> Combine
    Combine --> Report
```

**Diagram: Test and Coverage Pipeline**

Sources: [.github/workflows/ci.yml:39-82]()

### Test Organization

Tests are located in the `tests/` directory. The test suite validates:

- Python API functionality (`code_sandbox`, `prepare_deno_env`)
- CLI behavior across transport modes
- MCP protocol integration
- Dependency installation and isolation
- Error handling and output formatting

Sources: [Makefile:59-62]()

## CI/CD Pipeline

GitHub Actions orchestrates the complete validation and release pipeline.

### CI Jobs Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push to main"]
        PullRequest["pull_request"]
        Tag["push tag"]
    end
    
    subgraph "Parallel Jobs"
        LintJob["lint<br/>pre-commit run --all-files"]
        TestJob["test<br/>Python 3.10-3.14 matrix"]
    end
    
    subgraph "Sequential Jobs"
        CoverageJob["coverage<br/>Combine + validate 95%"]
        CheckJob["check<br/>alls-green validation"]
        ReleaseJob["release<br/>uv build + publish"]
    end
    
    Push --> LintJob
    Push --> TestJob
    PullRequest --> LintJob
    PullRequest --> TestJob
    Tag --> LintJob
    Tag --> TestJob
    
    LintJob --> CheckJob
    TestJob --> CoverageJob
    CoverageJob --> CheckJob
    
    CheckJob -.on tag.-> ReleaseJob
```

**Diagram: CI/CD Job Dependency Graph**

Sources: [.github/workflows/ci.yml:1-120]()

### Environment Configuration

Global CI environment variables:

```yaml
COLUMNS: 150          # Terminal width for formatted output
UV_PYTHON: 3.13       # Default Python version
UV_FROZEN: "1"        # Use frozen lockfile
```

Sources: [.github/workflows/ci.yml:10-13]()

### Job Definitions

#### Lint Job

```yaml
- uses: astral-sh/setup-uv@v6
- run: uv sync
- uses: denoland/setup-deno@v2
- uses: actions/cache@v4  # Cache pre-commit hooks
- run: uvx pre-commit run --all-files --verbose
```

Validates code formatting, linting, and type-checking for both Python and TypeScript. Uses pre-commit cache to speed up subsequent runs.

Sources: [.github/workflows/ci.yml:16-37]()

#### Test Job

Matrix strategy tests against five Python versions (3.10, 3.11, 3.12, 3.13, 3.14):

```yaml
strategy:
  matrix:
    python-version: ["3.10", "3.11", "3.12", "3.13", "3.14"]
env:
  UV_PYTHON: ${{ matrix.python-version }}
```

Each job:
1. Installs dependencies with `uv sync`
2. Runs `make test` with version-specific coverage file
3. Executes smoke test: `uv run mcp-run-python --deps numpy example`
4. Uploads coverage artifact

Sources: [.github/workflows/ci.yml:39-66]()

#### Coverage Job

Aggregates coverage from all Python versions and enforces 95% threshold:

```yaml
- uses: actions/download-artifact@v4  # Get all coverage files
- run: uvx coverage combine coverage
- run: uvx coverage report --fail-under 95
```

Sources: [.github/workflows/ci.yml:68-82]()

#### Release Job

Triggered only on tag pushes. Uses OIDC trusted publishing for secure PyPI uploads:

```yaml
if: success() && startsWith(github.ref, 'refs/tags/')
permissions:
  id-token: write
steps:
  - run: make build
  - run: uv build
  - run: uv publish --trusted-publishing always
```

Sources: [.github/workflows/ci.yml:93-119]()

## Code Quality Tools

### Pre-commit Hooks

Pre-commit hooks run automatically on `git commit`, enforcing quality standards before code enters the repository.

#### Hook Configuration

| Hook ID | Purpose | Files Affected |
|---------|---------|----------------|
| `check-yaml` | Validate YAML syntax | `*.yaml`, `*.yml` |
| `check-toml` | Validate TOML syntax | `*.toml` |
| `end-of-file-fixer` | Ensure files end with newline | All files |
| `trailing-whitespace` | Remove trailing whitespace | All files |
| `codespell` | Check for common typos | All text files |
| `format-ts` | Format TypeScript with `deno fmt` | `*.ts`, `*.js`, `*.json` |
| `lint-ts` | Lint TypeScript with `deno lint` | `*.ts`, `*.js`, `*.json` |
| `typecheck-ts` | Type-check TypeScript with `deno check` | `*.ts`, `*.js`, `*.json` |
| `format-py` | Format Python with `ruff format` | `*.py` |
| `lint-py` | Lint Python with `ruff check` | `*.py` |
| `typecheck-py` | Type-check Python with `basedpyright` | `*.py` |

Sources: [.pre-commit-config.yaml:1-60]()

### Python Quality Tools

#### Ruff

Fast Python linter and formatter. Configuration in `pyproject.toml`:

- **Format**: Applies automatic code formatting (Black-compatible)
- **Check**: Detects style issues, unused imports, type violations

Commands:
```bash
uv run ruff format          # Auto-format code
uv run ruff check --fix     # Fix auto-fixable issues
uv run ruff check           # Report issues
```

Sources: [Makefile:28-43]()

#### Basedpyright

Strict Python type checker. Validates type annotations and catches type errors at development time. Run with:

```bash
uv run basedpyright
```

Configuration in `pyproject.toml` sets strict type-checking rules.

Sources: [Makefile:52-54]()

### TypeScript Quality Tools

#### Deno Formatter

Built-in Deno formatter for TypeScript, JavaScript, and JSON:

```bash
cd mcp_run_python/deno && deno task format
```

Sources: [Makefile:24-26]()

#### Deno Linter

Built-in Deno linter with rules defined in `deno.jsonc`:

```bash
cd mcp_run_python/deno && deno task lint
```

Sources: [Makefile:36-38]()

#### Deno Type Checker

TypeScript compilation and type-checking:

```bash
cd mcp_run_python/deno && deno task typecheck
```

Requires `make build` to be run first to generate `prepareEnvCode.ts`.

Sources: [Makefile:48-50]()

## Quick Development Commands

Common development tasks:

| Task | Command | Description |
|------|---------|-------------|
| Initial setup | `make install` | Install all dependencies and hooks |
| Before commit | `make all` | Run complete validation pipeline |
| Fix formatting | `make format` | Auto-format Python and TypeScript |
| Check types | `make typecheck` | Validate type correctness |
| Run tests | `make test` | Execute test suite with coverage |
| Rebuild generated code | `make build` | Regenerate `prepareEnvCode.ts` |
| Manual pre-commit | `uvx pre-commit run --all-files` | Run all hooks manually |

## Troubleshooting

### Build Failures

**Problem**: `make build` fails or `prepareEnvCode.ts` is missing

**Solution**: 
1. Ensure `uv` is installed and working
2. Check that `build/prepare_env.py` exists
3. Run `make build` explicitly
4. Verify `mcp_run_python/deno/src/prepareEnvCode.ts` is created

Sources: [.gitignore:16]()

### Pre-commit Hook Failures

**Problem**: Git commit blocked by pre-commit hooks

**Solution**:
1. Review hook output for specific failures
2. Run `make format` to fix formatting issues
3. Run `make typecheck` to identify type errors
4. For manual bypass (not recommended): `git commit --no-verify`

Sources: [.pre-commit-config.yaml:1-60]()

### Coverage Below 95%

**Problem**: CI fails on coverage check

**Solution**:
1. Run `make test` locally to see coverage report
2. Identify untested code paths
3. Add tests for missing coverage
4. Verify coverage meets threshold: `uv run coverage report`

Sources: [.github/workflows/ci.yml:82]()

### Matrix Test Failures

**Problem**: Tests pass locally but fail in CI for specific Python versions

**Solution**:
1. Check matrix job logs for the failing Python version
2. Install that Python version locally with `uv python install X.Y`
3. Run tests with `UV_PYTHON=X.Y make test`
4. Fix version-specific incompatibilities

Sources: [.github/workflows/ci.yml:40-46]()

---

