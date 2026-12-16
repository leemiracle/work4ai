<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 9 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)

</details>



## Purpose and Scope

This document describes the development infrastructure that supports the Claude How-To repository, including version control configuration, quality assurance systems, continuous integration pipelines, and the EPUB build system. This infrastructure ensures code quality, automates documentation generation, and provides a consistent development experience.

For information about using Claude Code features in your own projects, see [Getting Started](#2). For details on creating and managing Claude Code plugins and extensions, see [Configuration & Extension](#11).

---

## Development Environment Overview

The repository uses modern Python tooling and GitHub Actions for automation. The development environment supports macOS, Linux, and CI environments.

**Development Environment Topology**

```mermaid
graph TB
    DEV["Developer Workstation"]
    
    subgraph "Local Tools"
        UV["uv<br/>Package Manager"]
        VENV[".venv/<br/>Virtual Environment"]
        PRECOMMIT[".pre-commit-config.yaml<br/>Local Quality Gates"]
    end
    
    subgraph "Quality Tools"
        RUFF["Ruff<br/>Linter & Formatter"]
        BANDIT["Bandit<br/>Security Scanner"]
        PYTEST["pytest<br/>Test Runner"]
    end
    
    subgraph "Configuration"
        PYPROJECT["pyproject.toml<br/>Tool Configuration"]
        REQDEV["requirements-dev.txt"]
        REQ["requirements.txt"]
    end
    
    subgraph "Version Control"
        GITIGNORE[".gitignore<br/>Exclusion Rules"]
        GIT["Git Repository"]
    end
    
    subgraph "CI/CD"
        WORKFLOW[".github/workflows/ci.yml<br/>Pipeline Definition"]
        ACTIONS["GitHub Actions"]
    end
    
    DEV --> UV
    UV --> VENV
    UV --> PRECOMMIT
    
    PRECOMMIT --> RUFF
    PRECOMMIT --> BANDIT
    PRECOMMIT --> PYTEST
    
    PYPROJECT --> RUFF
    PYPROJECT --> BANDIT
    PYPROJECT --> PYTEST
    
    REQDEV --> REQ
    UV --> REQDEV
    
    DEV --> GITIGNORE
    GITIGNORE --> GIT
    
    GIT --> WORKFLOW
    WORKFLOW --> ACTIONS
    ACTIONS --> RUFF
    ACTIONS --> BANDIT
    ACTIONS --> PYTEST
```

**Sources:** [.gitignore:1-68](), [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112](), [pyproject.toml:1-101]()

---

## Version Control Configuration

The `.gitignore` file defines exclusion patterns to keep the repository clean and prevent accidental commits of generated files, credentials, and development artifacts.

### Exclusion Categories

| Category | Patterns | Purpose |
|----------|----------|---------|
| **macOS Artifacts** | `.DS_Store`, `.AppleDouble`, `._*`, `.Spotlight-V100` | Operating system metadata files |
| **IDE Files** | `.vscode/`, `.idea/`, `*.swp`, `*.swo` | Editor-specific configurations |
| **Logs** | `*.log`, `npm-debug.log*`, `yarn-debug.log*` | Runtime logs and debug output |
| **Environment** | `.env`, `.env.local`, `.env.*.local` | Sensitive credentials and local config |
| **Temporary** | `*.tmp`, `*.temp`, `.claude/`, `blog-posts/` | Scratch files and working directories |
| **Build Artifacts** | `/*.epub`, `__pycache__/`, `*.py[cod]`, `dist/`, `build/` | Generated files from builds |
| **Python Cache** | `.pytest_cache/`, `.mypy_cache/`, `*.egg-info/` | Python tooling cache directories |
| **Virtual Env** | `.venv/` | Python virtual environment |

### Key Patterns

The root-level EPUB exclusion pattern `/*.epub` allows EPUB files in subdirectories while excluding them from the repository root, where the build system generates `claude-howto-guide.epub`.

**Sources:** [.gitignore:1-68]()

---

## Quality Gates & Pre-commit Hooks

The repository uses `pre-commit` to enforce quality standards before code enters version control. Hooks run automatically on `git commit` and can be executed manually with `pre-commit run --all-files`.

**Pre-commit Hook Architecture**

```mermaid
graph LR
    COMMIT["git commit"]
    
    subgraph "Pre-commit Framework"
        HOOK[".pre-commit-config.yaml"]
    end
    
    subgraph "Quality Checks"
        RUFF_LINT["ruff<br/>Linting"]
        RUFF_FMT["ruff-format<br/>Code Formatting"]
        BANDIT_SEC["bandit<br/>Security Scan"]
        CHECK_YAML["check-yaml"]
        CHECK_TOML["check-toml"]
        FIX_EOF["end-of-file-fixer"]
        FIX_WS["trailing-whitespace"]
        CHECK_LARGE["check-added-large-files"]
        CHECK_MERGE["check-merge-conflict"]
    end
    
    PASS["✓ Commit Allowed"]
    FAIL["✗ Commit Blocked"]
    
    COMMIT --> HOOK
    HOOK --> RUFF_LINT
    HOOK --> RUFF_FMT
    HOOK --> BANDIT_SEC
    HOOK --> CHECK_YAML
    HOOK --> CHECK_TOML
    HOOK --> FIX_EOF
    HOOK --> FIX_WS
    HOOK --> CHECK_LARGE
    HOOK --> CHECK_MERGE
    
    RUFF_LINT --> PASS
    RUFF_FMT --> PASS
    BANDIT_SEC --> PASS
    CHECK_YAML --> PASS
    CHECK_TOML --> PASS
    FIX_EOF --> PASS
    FIX_WS --> PASS
    CHECK_LARGE --> PASS
    CHECK_MERGE --> PASS
    
    RUFF_LINT --> FAIL
    RUFF_FMT --> FAIL
    BANDIT_SEC --> FAIL
    CHECK_YAML --> FAIL
    CHECK_TOML --> FAIL
    CHECK_LARGE --> FAIL
    CHECK_MERGE --> FAIL
```

**Sources:** [.pre-commit-config.yaml:1-55]()

### Hook Configuration

The pre-commit configuration defines three categories of hooks:

#### 1. Ruff Hooks (Code Quality)

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.2
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
        files: ^scripts/
      - id: ruff-format
        files: ^scripts/
```

**Configuration:** [.pre-commit-config.yaml:9-23]()

- **ruff-lint**: Applies linting rules with auto-fix enabled, fails if issues remain
- **ruff-format**: Enforces consistent code formatting (replaces Black)
- **Scope**: Only applies to `scripts/` directory

#### 2. Bandit Hook (Security)

```yaml
  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.10
    hooks:
      - id: bandit
        args: [-c, pyproject.toml]
        files: ^scripts/
        exclude: ^scripts/tests/
```

**Configuration:** [.pre-commit-config.yaml:25-35]()

- Scans Python code for security vulnerabilities
- Configured via `pyproject.toml` `[tool.bandit]` section
- Excludes test files where assertions may trigger false positives

#### 3. Standard Hooks (File Validation)

```yaml
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: check-yaml
        args: [--allow-multiple-documents]
      - id: check-toml
      - id: end-of-file-fixer
      - id: trailing-whitespace
      - id: check-added-large-files
        args: [--maxkb=1000]
      - id: check-merge-conflict
```

**Configuration:** [.pre-commit-config.yaml:37-54]()

- Validates YAML/TOML syntax
- Fixes common formatting issues (EOF, whitespace)
- Prevents accidental large file commits (>1MB threshold)
- Detects unresolved merge conflicts

**Sources:** [.pre-commit-config.yaml:1-55]()

---

## CI/CD Pipeline Architecture

The GitHub Actions CI pipeline runs on every push to `main` and on pull requests, providing automated quality checks and build validation.

**CI Pipeline Job Flow**

```mermaid
graph TB
    TRIGGER["Push to main<br/>or Pull Request"]
    
    subgraph "Parallel Quality Gates"
        LINT["lint<br/>Ruff Format & Lint"]
        SECURITY["security<br/>Bandit Scan"]
        TEST["test<br/>pytest Execution"]
    end
    
    BUILD["build<br/>EPUB Generation"]
    ARTIFACT["Upload Artifact<br/>claude-howto-guide.epub"]
    
    TRIGGER --> LINT
    TRIGGER --> SECURITY
    TRIGGER --> TEST
    
    LINT --> BUILD
    SECURITY --> BUILD
    TEST --> BUILD
    
    BUILD --> ARTIFACT
    
    subgraph "Concurrency Control"
        CANCEL["Cancel in-progress<br/>runs for same branch"]
    end
    
    TRIGGER --> CANCEL
```

**Sources:** [.github/workflows/ci.yml:1-112]()

### Pipeline Configuration

The workflow defines concurrency control to optimize resource usage:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

**Configuration:** [.github/workflows/ci.yml:10-12]()

This cancels in-progress runs when new commits are pushed to the same branch, preventing redundant builds.

### Job Definitions

#### lint Job

```yaml
jobs:
  lint:
    name: Lint & Format
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv python install 3.11
      - run: |
          uv venv
          uv pip install ruff
      - run: uv run ruff format --check scripts/
      - run: uv run ruff check scripts/
```

**Configuration:** [.github/workflows/ci.yml:15-37]()

- Installs `uv` package manager
- Creates virtual environment and installs Ruff
- Runs format check (fails if code is not formatted)
- Runs lint check (fails on linting errors)

#### security Job

```yaml
  security:
    name: Security Scan
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv python install 3.11
      - run: |
          uv venv
          uv pip install "bandit[toml]"
      - run: uv run bandit -c pyproject.toml -r scripts/ --exclude scripts/tests/
```

**Configuration:** [.github/workflows/ci.yml:39-58]()

- Installs Bandit with TOML support
- Scans `scripts/` directory recursively
- Uses configuration from `pyproject.toml`
- Excludes test files

#### test Job

```yaml
  test:
    name: Tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv python install 3.11
      - run: |
          uv venv
          uv pip install -r requirements.txt
          uv pip install pytest pytest-asyncio
      - run: uv run pytest scripts/tests/ -v --tb=short
```

**Configuration:** [.github/workflows/ci.yml:60-80]()

- Installs core dependencies from `requirements.txt`
- Installs pytest and pytest-asyncio
- Runs tests with verbose output and short tracebacks

#### build Job

```yaml
  build:
    name: Build EPUB
    runs-on: ubuntu-latest
    needs: [lint, security, test]
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv run scripts/build_epub.py
      - run: |
          if [ -f claude-howto-guide.epub ]; then
            echo "EPUB built successfully"
            ls -lh claude-howto-guide.epub
          else
            echo "EPUB file not found!"
            exit 1
          fi
      - uses: actions/upload-artifact@v4
        with:
          name: claude-howto-guide-epub
          path: claude-howto-guide.epub
          retention-days: 7
```

**Configuration:** [.github/workflows/ci.yml:82-111]()

- **Dependency**: Only runs after `lint`, `security`, and `test` jobs pass
- Executes `build_epub.py` using `uv run` (handles dependencies automatically)
- Verifies EPUB file was created
- Uploads artifact with 7-day retention

**Sources:** [.github/workflows/ci.yml:1-112]()

---

## Tool Configuration

All development tools are configured via `pyproject.toml`, providing a single source of truth for quality standards.

### Ruff Configuration

**Ruff Linting Rules**

```mermaid
graph TB
    RUFF["pyproject.toml<br/>[tool.ruff]"]
    
    subgraph "Enabled Rule Sets"
        E["E - pycodestyle errors"]
        W["W - pycodestyle warnings"]
        F["F - Pyflakes"]
        I["I - isort (imports)"]
        B["B - flake8-bugbear"]
        C4["C4 - comprehensions"]
        UP["UP - pyupgrade"]
        SIM["SIM - simplify"]
        TCH["TCH - type-checking"]
        RUF["RUF - Ruff-specific"]
        PTH["PTH - use-pathlib"]
        PL["PL - Pylint"]
        PERF["PERF - Perflint"]
    end
    
    subgraph "Ignored Rules"
        E501["E501 - Line too long"]
        PLR0913["PLR0913 - Too many args"]
        PLR2004["PLR2004 - Magic values"]
        PLR0915["PLR0915 - Too many stmts"]
    end
    
    RUFF --> E
    RUFF --> W
    RUFF --> F
    RUFF --> I
    RUFF --> B
    RUFF --> C4
    RUFF --> UP
    RUFF --> SIM
    RUFF --> TCH
    RUFF --> RUF
    RUFF --> PTH
    RUFF --> PL
    RUFF --> PERF
    
    RUFF -.-> E501
    RUFF -.-> PLR0913
    RUFF -.-> PLR2004
    RUFF -.-> PLR0915
```

**Sources:** [pyproject.toml:38-93]()

Key settings:

```toml
[tool.ruff]
target-version = "py310"
line-length = 88
include = ["scripts/**/*.py"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "B", "C4", "UP", "SIM", "TCH", "RUF", "PTH", "PL", "PERF"]
ignore = ["E501", "PLR0913", "PLR2004", "PLR0915"]
fixable = ["ALL"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
docstring-code-format = true
```

**Configuration:** [pyproject.toml:38-93]()

- **Target**: Python 3.10+
- **Line Length**: 88 characters (Black-compatible)
- **Scope**: Only `scripts/` directory
- **Auto-fix**: All rules can be auto-fixed where possible

### Bandit Configuration

```toml
[tool.bandit]
targets = ["scripts"]
exclude_dirs = ["scripts/tests", ".venv", "__pycache__"]
skips = ["B101", "B113"]
```

**Configuration:** [pyproject.toml:97-100]()

- **B101**: Skipped (assert statement usage in tests)
- **B113**: Skipped (httpx timeout false positive - timeout is configured)

### pytest Configuration

```toml
[tool.pytest.ini_options]
testpaths = ["scripts/tests"]
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
python_files = ["test_*.py"]
python_functions = ["test_*"]
addopts = "-v"
```

**Configuration:** [pyproject.toml:23-29]()

- Automatic async test detection
- Function-scoped event loops
- Verbose output by default

**Sources:** [pyproject.toml:1-101]()

---

## Dependency Management

The repository uses a two-tier dependency structure:

### Core Dependencies

**requirements.txt** defines runtime dependencies for the EPUB build system:

| Package | Purpose |
|---------|---------|
| `ebooklib` | EPUB file generation and manipulation |
| `markdown` | Markdown to HTML conversion |
| `beautifulsoup4` | HTML parsing and modification |
| `httpx` | Async HTTP client for Mermaid rendering |
| `pillow` | Cover image generation |
| `tenacity` | Retry logic for API calls |

**Sources:** [requirements.txt:1-7]()

### Development Dependencies

**requirements-dev.txt** extends core dependencies with development tools:

```
-r requirements.txt

# Testing
pytest>=7.0
pytest-asyncio>=0.21

# Code Quality
pre-commit>=3.6.0
ruff>=0.8.0
bandit[toml]>=1.7.7
```

**Sources:** [requirements-dev.txt:1-12]()

**Package Manager Integration**

```mermaid
graph LR
    UV["uv<br/>Package Manager"]
    
    subgraph "Dependency Files"
        PYPROJECT["pyproject.toml<br/>Project Metadata"]
        REQ["requirements.txt<br/>Core Dependencies"]
        REQDEV["requirements-dev.txt<br/>Dev Dependencies"]
    end
    
    subgraph "Usage"
        INLINE["uv run<br/>Inline Dependencies<br/>(PEP 723)"]
        VENV["uv venv<br/>Virtual Environment"]
        INSTALL["uv pip install<br/>Explicit Installation"]
    end
    
    UV --> PYPROJECT
    UV --> REQ
    UV --> REQDEV
    
    UV --> INLINE
    UV --> VENV
    UV --> INSTALL
    
    PYPROJECT --> INLINE
    REQ --> INSTALL
    REQDEV --> INSTALL
```

**Sources:** [scripts/README.md:1-116](), [requirements.txt:1-7](), [requirements-dev.txt:1-12]()

The `uv` package manager provides three usage modes:

1. **Inline mode**: `uv run scripts/build_epub.py` automatically installs dependencies from PEP 723 script metadata
2. **Virtual environment**: `uv venv` creates isolated environment, `uv pip install -r requirements.txt` installs dependencies
3. **Direct installation**: Dependencies declared in `pyproject.toml` `[project.dependencies]`

**Sources:** [scripts/README.md:22-42](), [pyproject.toml:8-15]()

---

## Development Workflow

**Complete Development Cycle**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git
    participant PreCommit as Pre-commit Hooks
    participant CI as GitHub Actions CI
    
    Dev->>Dev: Write/modify code
    Dev->>Git: git add
    Dev->>Git: git commit
    
    Git->>PreCommit: Trigger hooks
    PreCommit->>PreCommit: ruff format --check
    PreCommit->>PreCommit: ruff check
    PreCommit->>PreCommit: bandit scan
    PreCommit->>PreCommit: YAML/TOML validation
    PreCommit->>PreCommit: File checks
    
    alt Hooks Pass
        PreCommit-->>Git: ✓ Allow commit
        Git-->>Dev: Commit created
        Dev->>Git: git push
        Git->>CI: Trigger workflow
        
        par Parallel Jobs
            CI->>CI: lint job
            CI->>CI: security job
            CI->>CI: test job
        end
        
        alt All Jobs Pass
            CI->>CI: build job
            CI->>CI: Generate EPUB
            CI->>CI: Upload artifact
            CI-->>Dev: ✓ All checks passed
        else Any Job Fails
            CI-->>Dev: ✗ Build failed
        end
        
    else Hooks Fail
        PreCommit-->>Git: ✗ Block commit
        Git-->>Dev: Fix issues and retry
    end
```

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112]()

### Local Development Setup

1. **Install pre-commit hooks**:
   ```bash
   uv pip install pre-commit
   pre-commit install
   ```

2. **Run checks manually**:
   ```bash
   pre-commit run --all-files
   ```

3. **Build EPUB locally**:
   ```bash
   uv run scripts/build_epub.py
   ```

4. **Run tests**:
   ```bash
   uv run pytest scripts/tests/ -v
   ```

**Sources:** [scripts/README.md:22-95](), [.pre-commit-config.yaml:1-3]()

---

## Summary

The development infrastructure provides multiple layers of quality assurance:

| Layer | Tool | Trigger | Scope |
|-------|------|---------|-------|
| **Pre-commit** | Ruff, Bandit, Standard hooks | `git commit` | Local validation |
| **CI Lint** | Ruff format + check | Push/PR | Format & style enforcement |
| **CI Security** | Bandit | Push/PR | Vulnerability detection |
| **CI Test** | pytest | Push/PR | Functional validation |
| **CI Build** | build_epub.py | Push/PR (after tests) | Integration validation |

This layered approach ensures issues are caught early (pre-commit), with redundant checks in CI to prevent bypasses. The build job serves as the final integration test, verifying that all components work together to produce the EPUB documentation.

For detailed information about the EPUB build system architecture, see [EPUB Build System](#9.3). For specifics about the repository structure and file organization, see [Repository Structure & Development Environment](#9.1).

**Sources:** [.pre-commit-config.yaml:1-55](), [.github/workflows/ci.yml:1-112](), [pyproject.toml:1-101](), [.gitignore:1-68]()

---

