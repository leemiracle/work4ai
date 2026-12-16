<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 9 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)
- [uv.lock](uv.lock)

</details>



This guide provides information for developers who want to contribute to or extend the `reverse-api-engineer` project. It covers development environment setup, the build system, code quality tools, version management, and the release process.

For detailed information about specific subsystems:
- **Project Structure**: See [Project Structure](#9.1)
- **Dependency Management**: See [Dependency Management](#9.2)  
- **Contributing Guidelines**: See [Contributing](#9.3)

---

## Development Environment Setup

The project uses `uv` for dependency management and `hatchling` as the build backend. All development can be done with a minimal set of commands.

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/kalil0321/reverse-api-engineer.git
cd reverse-api-engineer

# Install dependencies (creates virtual environment automatically)
uv sync

# Install Playwright browsers
playwright install chromium

# Run the CLI locally
uv run reverse-api-engineer
```

The `uv sync` command reads [pyproject.toml:23-36]() and [uv.lock]() to install all core dependencies plus optional extras that are needed for development.

### Development Dependencies

Development tools are defined in [pyproject.toml:70-74]():

| Tool | Version | Purpose |
|------|---------|---------|
| `mypy` | ≥1.19.1 | Static type checking |
| `ruff` | ≥0.14.10 | Linting and formatting |

These tools are installed automatically with `uv sync` and configured in the same file.

**Sources:** [pyproject.toml:1-116](), [CONTRIBUTING.md:1-47]()

---

## Build System Architecture

The project uses a modern Python build system centered around `uv` for package management and `hatchling` for building distributions.

```mermaid
graph TB
    subgraph "Source Files"
        PyProject["pyproject.toml<br/>Project metadata & config"]
        SourceCode["src/reverse_api/<br/>Python modules"]
        UVLock["uv.lock<br/>Exact dependency versions"]
    end
    
    subgraph "Build Tools"
        UV["uv<br/>Package manager"]
        Hatchling["hatchling<br/>Build backend"]
    end
    
    subgraph "Build Artifacts"
        Wheel["dist/*.whl<br/>Wheel distribution"]
        Tarball["dist/*.tar.gz<br/>Source distribution"]
    end
    
    subgraph "Quality Tools"
        Ruff["ruff<br/>Linter & Formatter"]
        MyPy["mypy<br/>Type checker"]
    end
    
    PyProject --> UV
    UVLock --> UV
    SourceCode --> Hatchling
    PyProject --> Hatchling
    
    UV --> Hatchling
    Hatchling --> Wheel
    Hatchling --> Tarball
    
    PyProject --> Ruff
    PyProject --> MyPy
    SourceCode --> Ruff
    SourceCode --> MyPy
```

**Diagram: Build System Dependencies and Artifacts**

### Key Build Configuration

The build backend is specified in [pyproject.toml:60-62]():

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

The package is built from the `src` layout, configured in [pyproject.toml:67-68]():

```toml
[tool.hatch.build.targets.wheel]
packages = ["src/reverse_api"]
```

This ensures that only the `reverse_api` package is included in distributions, excluding tests, scripts, and other development files.

**Sources:** [pyproject.toml:60-68]()

---

## Code Quality Tools

### Ruff Configuration

Ruff is configured for both linting and formatting in [pyproject.toml:76-99](). The configuration enforces:

| Setting | Value | Description |
|---------|-------|-------------|
| `line-length` | 150 | Maximum line length for code and docstrings |
| `target-version` | py311 | Minimum Python version (3.11) |
| `select` | E, W, F, I, C, B, UP | Error categories to check |
| `max-complexity` | 25 | Maximum McCabe complexity per function |
| `quote-style` | double | Use double quotes for strings |

The selected linter categories include:
- **E/W**: pycodestyle errors and warnings
- **F**: pyflakes (undefined names, unused imports)
- **I**: isort (import sorting)
- **C**: flake8-comprehensions (list/dict comprehension improvements)
- **B**: flake8-bugbear (common bug patterns)
- **UP**: pyupgrade (modern Python idioms)

To run linting:
```bash
uv run ruff check src/
uv run ruff format src/
```

### MyPy Configuration

MyPy is configured with strict type checking in [pyproject.toml:101-115](). Key settings:

```toml
[tool.mypy]
python_version = "3.11"
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
strict_equality = true
ignore_missing_imports = true
```

This enforces:
- All functions must have type annotations
- Type checking within untyped definitions
- Strict equality checking (no implicit bool conversion)
- Missing third-party stubs are ignored

To run type checking:
```bash
uv run mypy src/reverse_api
```

**Sources:** [pyproject.toml:76-115]()

---

## Version Management System

The project uses a single-source-of-truth versioning system to avoid version drift between different files.

```mermaid
graph LR
    subgraph "Single Source"
        PyProjectVersion["pyproject.toml<br/>version = '0.3.2'"]
    end
    
    subgraph "Runtime Detection"
        InitPy["__init__.py<br/>importlib.metadata.version()"]
    end
    
    subgraph "Build Metadata"
        WheelMeta["*.whl metadata<br/>Version: 0.3.2"]
    end
    
    subgraph "CLI Display"
        CLIVersion["--version flag<br/>reverse-api-engineer 0.3.2"]
    end
    
    PyProjectVersion --> WheelMeta
    WheelMeta --> InitPy
    InitPy --> CLIVersion
    
    style PyProjectVersion fill:#f9f9f9
```

**Diagram: Single Source Version Flow**

### Version Declaration

The version is defined **only** in [pyproject.toml:3]():

```toml
version = "0.3.2"
```

### Runtime Version Detection

The [src/reverse_api/__init__.py:1-9]() module reads the version dynamically:

```python
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("reverse-api-engineer")
except PackageNotFoundError:
    __version__ = "0.0.0.dev"
```

This approach:
- **During development** (before install): Shows `0.0.0.dev`
- **After installation**: Shows the correct version from package metadata
- **Never requires manual edits** to `__init__.py`

### Updating the Version

To change the version:
1. Edit [pyproject.toml:3]() only
2. Run the clean build script (see below)
3. The new version propagates automatically

**Warning:** Never manually edit `__version__` in `__init__.py`. It will be overwritten on the next build.

**Sources:** [pyproject.toml:1-10](), [src/reverse_api/__init__.py:1-9](), [RELEASING.md:1-50]()

---

## Building and Testing

### Clean Build Process

The project includes a clean build script at [scripts/clean_build.sh:1-32]() that removes all build artifacts before building to prevent stale bytecode issues.

```mermaid
graph TB
    Start["scripts/clean_build.sh"] --> Clean1["Remove __pycache__"]
    Clean1 --> Clean2["Remove *.pyc, *.pyo"]
    Clean2 --> Clean3["Remove dist/ build/"]
    Clean3 --> Clean4["Remove *.egg-info"]
    Clean4 --> Build["uv build"]
    Build --> Wheel["dist/*.whl"]
    Build --> Tarball["dist/*.tar.gz"]
    
    style Start fill:#f9f9f9
    style Build fill:#f9f9f9
```

**Diagram: Clean Build Workflow**

The script performs:
1. **Cache removal**: Deletes all `__pycache__` directories and `.pyc` files
2. **Artifact removal**: Removes `dist/`, `build/`, and `*.egg-info` directories
3. **Build**: Runs `uv build` to create fresh distributions
4. **Display**: Lists built artifacts in `dist/`

To execute:
```bash
./scripts/clean_build.sh
```

### Local Testing

To test changes locally without publishing:

```bash
# Install in editable mode
uv pip install -e .

# Run the CLI
reverse-api-engineer

# Or run directly with uv
uv run reverse-api-engineer
```

Editable mode creates a link to your source directory, so changes take effect immediately without reinstalling.

**Sources:** [scripts/clean_build.sh:1-32](), [CONTRIBUTING.md:14-22]()

---

## Development Workflow

The following diagram shows the typical development workflow from code changes to local testing:

```mermaid
graph TB
    subgraph "Development Cycle"
        Edit["Edit source code<br/>src/reverse_api/"]
        Lint["Run ruff check/format"]
        Type["Run mypy"]
        Test["Test locally<br/>uv run reverse-api-engineer"]
        Commit["git commit"]
    end
    
    subgraph "Quality Gates"
        LintPass{{"Linting<br/>passes?"}}
        TypePass{{"Type check<br/>passes?"}}
        TestPass{{"Manual test<br/>passes?"}}
    end
    
    Edit --> Lint
    Lint --> LintPass
    LintPass -->|No| Edit
    LintPass -->|Yes| Type
    Type --> TypePass
    TypePass -->|No| Edit
    TypePass -->|Yes| Test
    Test --> TestPass
    TestPass -->|No| Edit
    TestPass -->|Yes| Commit
```

**Diagram: Development and Quality Assurance Workflow**

### Pre-Commit Checklist

Before committing code:

1. **Format code**: `uv run ruff format src/`
2. **Fix linting issues**: `uv run ruff check --fix src/`
3. **Check types**: `uv run mypy src/reverse_api`
4. **Test locally**: `uv run reverse-api-engineer` (run actual commands)
5. **Verify changes**: Ensure new functionality works as expected

**Sources:** [pyproject.toml:76-115](), [CONTRIBUTING.md:24-28]()

---

## Release Process

The release process is documented in [RELEASING.md:1-50](). The workflow ensures clean builds and consistent versioning.

### Release Steps

```mermaid
graph TB
    UpdateVersion["1. Update version<br/>in pyproject.toml"]
    UpdateChangelog["2. Update CHANGELOG.md"]
    CleanBuild["3. Run clean_build.sh"]
    Commit["4. git commit"]
    Tag["5. git tag vX.Y.Z"]
    Push["6. git push origin main"]
    PushTag["7. git push origin vX.Y.Z"]
    Publish["8. uv publish"]
    
    UpdateVersion --> UpdateChangelog
    UpdateChangelog --> CleanBuild
    CleanBuild --> Commit
    Commit --> Tag
    Tag --> Push
    Push --> PushTag
    PushTag --> Publish
    
    style UpdateVersion fill:#f9f9f9
    style CleanBuild fill:#f9f9f9
    style Publish fill:#f9f9f9
```

**Diagram: Release Process Flow**

### Publishing to PyPI

The final step uses `uv publish` to upload to PyPI:

```bash
# Set API token (or use .env file)
export UV_PUBLISH_TOKEN="pypi-..."

# Publish distributions
uv publish
```

This uploads both the wheel (`.whl`) and source distribution (`.tar.gz`) from the `dist/` directory.

### Version Tagging Convention

Git tags follow semantic versioning with a `v` prefix:

```bash
git tag v0.3.2 -m "Release v0.3.2: Description"
```

The tag message should include a brief description of changes. Detailed notes go in [CHANGELOG.md]().

**Sources:** [RELEASING.md:1-50](), [scripts/clean_build.sh:1-32]()

---

## Entry Point Configuration

The CLI is exposed via console scripts in [pyproject.toml:57-58]():

```toml
[project.scripts]
reverse-api-engineer = "reverse_api.cli:main"
```

This creates the `reverse-api-engineer` command that:
1. Imports the `main` function from [src/reverse_api/cli.py]()
2. Executes it as the entry point
3. Makes the command available system-wide after installation

When developing locally, use `uv run reverse-api-engineer` to execute without installation.

**Sources:** [pyproject.toml:57-58]()

---

## Optional Dependencies

The project defines optional extras for features that not all users need, configured in [pyproject.toml:38-50]():

| Extra | Packages | Purpose |
|-------|----------|---------|
| `agent` | `stagehand` | Agent mode with Stagehand provider |
| `pricing` | `litellm>=1.0.0` | LiteLLM pricing database integration |
| `collector` | `markdownify`, `beautifulsoup4` | Collector mode HTML parsing |

**Note:** `browser-use` must be installed separately from git as PyPI doesn't allow git dependencies in package metadata.

To install with extras:
```bash
# Install with pricing support
uv pip install -e ".[pricing]"

# Install with all extras
uv pip install -e ".[agent,pricing,collector]"
```

**Sources:** [pyproject.toml:38-50]()

---

## File Organization

The project follows Python's `src` layout to avoid import conflicts during development:

```
reverse-api-engineer/
├── src/reverse_api/          # Main package
│   ├── __init__.py           # Version declaration
│   ├── cli.py                # CLI entry point
│   ├── config.py             # Configuration management
│   ├── browser/              # Browser automation
│   ├── engineer/             # Reverse engineering engines
│   └── ...
├── scripts/                  # Build and utility scripts
│   └── clean_build.sh        # Clean build script
├── pyproject.toml            # Project metadata and config
├── uv.lock                   # Locked dependencies
└── README.md                 # User documentation
```

For detailed module organization, see [Project Structure](#9.1).

**Sources:** [pyproject.toml:67-68]()

---

## Summary

The development environment for `reverse-api-engineer` is designed for simplicity and reproducibility:

- **Package Manager**: `uv` for fast, reproducible builds
- **Build Backend**: `hatchling` for wheel/sdist generation
- **Version Management**: Single source in `pyproject.toml`
- **Code Quality**: Ruff for linting/formatting, MyPy for type checking
- **Clean Builds**: Automated script to prevent stale bytecode issues

The workflow emphasizes local testing with `uv run`, strict code quality checks, and a streamlined release process. All configuration lives in `pyproject.toml`, eliminating scattered config files.

**Sources:** [pyproject.toml:1-116](), [RELEASING.md:1-50](), [CONTRIBUTING.md:1-47]()

---

