<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 8 Project Structure · fetched 2026-11-18 -->

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)
- [integrations/python/CLAUDE.md](integrations/python/CLAUDE.md)
- [integrations/python/zep_autogen/CHANGELOG.md](integrations/python/zep_autogen/CHANGELOG.md)
- [integrations/python/zep_autogen/Makefile](integrations/python/zep_autogen/Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the physical organization of the Zep repository, including the UV workspace structure, integration packages, examples, and development tools. For information about contributing to the repository, see [Contributing](#7.1). For details on developing new integration packages, see [Integration Package Development](#7.2).

---

## Repository Organization

The Zep repository is organized as a UV workspace with multiple packages and components. The workspace structure enables shared dependency management, consistent development tooling, and streamlined CI/CD workflows.

```mermaid
graph TD
    ROOT["Repository Root<br/>(UV Workspace)"]
    
    PYPROJECT["pyproject.toml<br/>(workspace config)"]
    INTEGRATIONS["integrations/<br/>(integration packages)"]
    EXAMPLES["examples/<br/>(sample applications)"]
    LEGACY["legacy/<br/>(deprecated code)"]
    GITHUB[".github/<br/>(CI/CD workflows)"]
    ASSETS["assets/<br/>(logos, images)"]
    
    ROOT --> PYPROJECT
    ROOT --> INTEGRATIONS
    ROOT --> EXAMPLES
    ROOT --> LEGACY
    ROOT --> GITHUB
    ROOT --> ASSETS
    
    INTEGRATIONS --> PYTHON["python/<br/>(Python integrations)"]
    
    PYTHON --> AUTOGEN["zep_autogen/<br/>(AutoGen package)"]
    PYTHON --> CREWAI["zep_crewai/<br/>(CrewAI package)"]
    PYTHON --> LIVEKIT["zep_livekit/<br/>(LiveKit package)"]
    PYTHON --> CLAUDE["CLAUDE.md<br/>(integration guide)"]
    
    GITHUB --> WORKFLOWS["workflows/<br/>(GitHub Actions)"]
    WORKFLOWS --> TEST_WF["test-integrations.yml"]
    WORKFLOWS --> RELEASE_WF["release-integrations.yml"]
```

Sources: [README.md:61-68](), [README.md:104-128](), [.github/workflows/README.md:1-86]()

### Top-Level Directory Structure

| Directory/File | Purpose |
|---------------|---------|
| `pyproject.toml` | Workspace root configuration for UV |
| `integrations/` | Framework integration packages (AutoGen, CrewAI, LiveKit) |
| `examples/` | Sample applications and quickstart projects |
| `legacy/` | Deprecated Community Edition code |
| `.github/` | CI/CD workflows and GitHub configuration |
| `assets/` | Brand assets, logos, and images |
| `README.md` | Repository overview and getting started guide |
| `CONTRIBUTING.md` | Contribution guidelines and development workflow |

Sources: [README.md:61-68](), [README.md:104-110]()

---

## UV Workspace Configuration

The repository uses UV (Universal Virtualenv) for package management with workspace features. This enables managing multiple packages with shared dependencies in a single virtual environment.

```mermaid
graph LR
    subgraph "UV Workspace"
        ROOT_PROJ["pyproject.toml<br/>(root)"]
        VENV[".venv/<br/>(shared virtualenv)"]
        
        subgraph "Workspace Members"
            ZEP_MAIN["zep<br/>(main package)"]
            AUTOGEN_PKG["integrations/python/zep_autogen<br/>(autogen integration)"]
            CREWAI_PKG["integrations/python/zep_crewai<br/>(crewai integration)"]
            LIVEKIT_PKG["integrations/python/zep_livekit<br/>(livekit integration)"]
        end
    end
    
    ROOT_PROJ --> VENV
    VENV --> ZEP_MAIN
    VENV --> AUTOGEN_PKG
    VENV --> CREWAI_PKG
    VENV --> LIVEKIT_PKG
```

Sources: [README.md:70-103]()

### Workspace Commands

The UV workspace provides centralized dependency management across all packages:

| Command | Purpose |
|---------|---------|
| `uv sync` | Install/update all workspace dependencies |
| `uv add <package>` | Add dependency to main package |
| `uv add --project integrations/python/zep_autogen <package>` | Add dependency to specific integration |
| `uv run --project integrations/python/zep_autogen pytest` | Run tests for specific package |
| `uv build` | Build all workspace packages |

Sources: [README.md:111-117]()

### Root Configuration

The workspace root configuration is minimal, defining only workspace membership:

[pyproject.toml:1-7]()

The root `pyproject.toml` contains:
- Package name: `zep`
- Python version requirement: `>=3.12`
- Empty dependencies list (dependencies defined in individual packages)

Sources: [pyproject.toml:1-7]()

---

## Integration Package Structure

Each integration package follows a standardized structure to ensure consistency across frameworks. All Python integrations are located in `integrations/python/{framework}/`.

```mermaid
graph TD
    PKG_ROOT["integrations/python/zep_{framework}/"]
    
    SRC["src/<br/>(source code)"]
    TESTS["tests/<br/>(test suite)"]
    EXAMPLES["examples/<br/>(usage examples)"]
    CONFIG["pyproject.toml<br/>(package config)"]
    README["README.md<br/>(documentation)"]
    CHANGELOG["CHANGELOG.md<br/>(version history)"]
    MAKEFILE["Makefile<br/>(dev commands)"]
    
    PKG_ROOT --> SRC
    PKG_ROOT --> TESTS
    PKG_ROOT --> EXAMPLES
    PKG_ROOT --> CONFIG
    PKG_ROOT --> README
    PKG_ROOT --> CHANGELOG
    PKG_ROOT --> MAKEFILE
    
    SRC --> INIT["__init__.py<br/>(version export)"]
    SRC --> MEMORY["memory.py<br/>(core integration)"]
    SRC --> EXCEPTIONS["exceptions.py<br/>(error handling)"]
    
    TESTS --> TEST_BASIC["test_basic.py<br/>(unit tests)"]
    TESTS --> TEST_INT["test_integration.py<br/>(integration tests)"]
```

Sources: [integrations/python/CLAUDE.md:7-23](), [.github/workflows/README.md:46-58]()

### Standard Package Components

Each integration package must include:

#### Source Code (`src/zep_{framework}/`)
- `__init__.py` - Package entry point with version export
- `memory.py` - Core memory integration class implementing framework interface
- `exceptions.py` - Framework-specific exception classes

Sources: [integrations/python/CLAUDE.md:11-14]()

#### Tests (`tests/`)
- Import and structure validation tests
- Mock client tests for method verification
- Integration tests (optional, requires API key)

Sources: [integrations/python/CLAUDE.md:115-129]()

#### Configuration (`pyproject.toml`)
Standard sections include:
- `[project]` - Package metadata, dependencies
- `[project.optional-dependencies]` - Development dependencies
- `[tool.mypy]` - Type checking configuration
- `[tool.ruff]` - Linting configuration
- `[tool.pytest.ini_options]` - Test runner configuration

Sources: [integrations/python/CLAUDE.md:80-109]()

#### Development Tools

**Makefile** - Standardized development commands:

| Target | Purpose |
|--------|---------|
| `make install` | Install package and dependencies |
| `make format` | Format code with ruff |
| `make lint` | Run linting checks |
| `make type-check` | Run mypy type checking |
| `make test` | Run test suite |
| `make test-cov` | Run tests with coverage report |
| `make all` | Run format, lint, type-check, and test |
| `make pre-commit` | Development checks with auto-fixes |
| `make ci` | Strict CI-style checks |
| `make build` | Build package distribution |
| `make clean` | Remove build artifacts |

Sources: [integrations/python/zep_autogen/Makefile:1-72]()

#### Documentation
- `README.md` - Installation, usage, configuration, troubleshooting
- `CHANGELOG.md` - Version history following Keep a Changelog format

Sources: [integrations/python/zep_autogen/CHANGELOG.md:1-29]()

---

## Package Dependencies and Patterns

### Core Integration Dependencies

All integration packages share common dependencies:

```mermaid
graph TD
    INTEGRATION["zep_{framework}<br/>(integration package)"]
    
    ZEP_CLOUD["zep-cloud>=3.0.0rc1<br/>(Zep Cloud SDK)"]
    FRAMEWORK["framework-specific-deps<br/>(e.g., autogen-core)"]
    TYPING["typing-extensions>=4.0.0<br/>(type hints)"]
    
    DEV_PYTEST["pytest>=7.0.0<br/>(testing)"]
    DEV_COV["pytest-cov<br/>(coverage)"]
    DEV_ASYNC["pytest-asyncio<br/>(async tests)"]
    DEV_RUFF["ruff>=0.1.0<br/>(linting)"]
    DEV_MYPY["mypy>=1.0.0<br/>(type checking)"]
    
    INTEGRATION --> ZEP_CLOUD
    INTEGRATION --> FRAMEWORK
    INTEGRATION --> TYPING
    
    INTEGRATION -.->|dev dependencies| DEV_PYTEST
    INTEGRATION -.->|dev dependencies| DEV_COV
    INTEGRATION -.->|dev dependencies| DEV_ASYNC
    INTEGRATION -.->|dev dependencies| DEV_RUFF
    INTEGRATION -.->|dev dependencies| DEV_MYPY
```

Sources: [integrations/python/CLAUDE.md:82-100]()

### Python Version Support

Integrations target Python 3.10+ for broad compatibility:
- **Requires**: `>=3.10` (minimum supported version)
- **Tested**: Python 3.10, 3.11, 3.12, 3.13 in CI/CD
- **MyPy target**: `python_version = "3.10"`
- **Ruff target**: `target-version = "py310"`

Sources: [integrations/python/CLAUDE.md:86-109](), [.github/workflows/README.md:11]()

---

## CI/CD Workflow Structure

The `.github/workflows/` directory contains automated testing and release workflows.

```mermaid
graph TD
    WF_DIR[".github/workflows/"]
    
    TEST_WF["test-integrations.yml<br/>(PR testing)"]
    RELEASE_WF["release-integrations.yml<br/>(package releases)"]
    README_WF["README.md<br/>(workflow docs)"]
    
    WF_DIR --> TEST_WF
    WF_DIR --> RELEASE_WF
    WF_DIR --> README_WF
    
    subgraph "test-integrations.yml"
        DETECT["Path filter detection<br/>(changed packages)"]
        MATRIX["Test matrix<br/>(Python 3.10-3.13)"]
        ACTION["test-integration action<br/>(lint, type-check, test)"]
        CODECOV["Upload to Codecov"]
    end
    
    subgraph "release-integrations.yml"
        TAG["GitHub release tag<br/>(zep-{pkg}-v{ver})"]
        BUILD["Build package"]
        VERIFY["Run test suite"]
        PUBLISH["Publish to PyPI<br/>(trusted publishing)"]
    end
    
    TEST_WF --> DETECT
    DETECT --> MATRIX
    MATRIX --> ACTION
    ACTION --> CODECOV
    
    RELEASE_WF --> TAG
    TAG --> VERIFY
    VERIFY --> BUILD
    BUILD --> PUBLISH
```

Sources: [.github/workflows/README.md:1-86]()

### Workflow Triggers

**test-integrations.yml:**
- Pull requests with changes in `integrations/python/**`
- Push to `main` branch with changes in `integrations/python/**`

**release-integrations.yml:**
- GitHub releases with tags matching `zep-{package}-v{version}` pattern
- Manual workflow dispatch with package selection

Sources: [.github/workflows/README.md:14-27]()

### Path-Based Change Detection

The workflows automatically detect which packages have changed to run targeted tests:

```mermaid
graph LR
    PR["Pull Request"]
    FILTER["Path Filter"]
    
    AUTOGEN_PATH["integrations/python/zep_autogen/**"]
    CREWAI_PATH["integrations/python/zep_crewai/**"]
    LIVEKIT_PATH["integrations/python/zep_livekit/**"]
    
    TEST_AUTOGEN["Test zep_autogen"]
    TEST_CREWAI["Test zep_crewai"]
    TEST_LIVEKIT["Test zep_livekit"]
    
    PR --> FILTER
    FILTER --> AUTOGEN_PATH
    FILTER --> CREWAI_PATH
    FILTER --> LIVEKIT_PATH
    
    AUTOGEN_PATH --> TEST_AUTOGEN
    CREWAI_PATH --> TEST_CREWAI
    LIVEKIT_PATH --> TEST_LIVEKIT
```

Sources: [.github/workflows/README.md:8-12]()

---

## Examples and Quickstarts

The `examples/` directory contains sample applications demonstrating Zep integration patterns. Examples are organized by complexity and use case.

```mermaid
graph TD
    EXAMPLES["examples/"]
    
    PYTHON["python/<br/>(Python examples)"]
    QUICKSTART["quickstarts/<br/>(starter projects)"]
    DEMOS["demos/<br/>(full applications)"]
    
    EXAMPLES --> PYTHON
    EXAMPLES --> QUICKSTART
    EXAMPLES --> DEMOS
    
    PYTHON --> SIMPLE["simple.py<br/>(basic client usage)"]
    PYTHON --> ADVANCED["advanced.py<br/>(custom ontology)"]
    
    DEMOS --> AGENT_MEM["agent-memory-example/<br/>(Streamlit comparison)"]
    
    QUICKSTART --> REAL_ESTATE["real-estate-dashboard/<br/>(domain-specific)"]
```

Sources: [README.md:59](), [README.md:63-68]()

### Example Categories

| Category | Purpose | Files |
|----------|---------|-------|
| Basic Python | Simple Zep client usage, message handling | `examples/python/simple.py`, `advanced.py` |
| Agent Memory | Side-by-side comparison with/without memory | `examples/demos/agent-memory-example/` |
| Quickstarts | Domain-specific implementations | `examples/quickstarts/real-estate-dashboard/` |

For detailed information about specific examples, see [Examples and Quickstarts](#5).

Sources: [README.md:63-68]()

---

## Legacy Code Structure

The deprecated Community Edition code has been moved to the `legacy/` directory. This code is no longer maintained and exists only for historical reference.

```mermaid
graph TD
    LEGACY["legacy/<br/>(deprecated)"]
    
    GO_MOD["go.mod<br/>(Go module)"]
    GO_SRC["pkg/<br/>(Go source code)"]
    CE_DOCS["docs/<br/>(old documentation)"]
    
    LEGACY --> GO_MOD
    LEGACY --> GO_SRC
    LEGACY --> CE_DOCS
    
    NOTE["⚠️ Not supported<br/>Use Zep Cloud instead"]
    
    LEGACY -.-> NOTE
```

Sources: [README.md:148-154]()

The Community Edition was written in Go and provided self-hosted memory capabilities. With the transition to Zep Cloud and Graphiti, this code is no longer supported. Users should migrate to:
- **Zep Cloud** for production deployments
- **Graphiti** for open-source knowledge graph functionality

Sources: [README.md:148-154]()

---

## Package Naming Conventions

### Integration Packages

Integration packages follow consistent naming patterns:

| Pattern | Example | Purpose |
|---------|---------|---------|
| Package name | `zep-autogen` | PyPI distribution name |
| Module name | `zep_autogen` | Python import name |
| Directory | `integrations/python/zep_autogen/` | Repository location |
| Release tag | `zep-autogen-v0.1.0` | GitHub release version |

Sources: [integrations/python/CLAUDE.md:83](), [.github/workflows/README.md:26]()

### File Naming Standards

Within each package:
- Source files: lowercase with underscores (e.g., `memory.py`, `exceptions.py`)
- Test files: prefix with `test_` (e.g., `test_basic.py`, `test_integration.py`)
- Examples: descriptive names (e.g., `autogen_basic.py`, `graph_memory_example.py`)

Sources: [integrations/python/CLAUDE.md:9-22]()

---

## Development Workspace Flow

The following diagram shows how developers interact with the workspace structure during development:

```mermaid
graph TD
    DEV["Developer"]
    
    CLONE["git clone repository"]
    SYNC["uv sync<br/>(install deps)"]
    ACTIVATE["source .venv/bin/activate<br/>(activate env)"]
    
    WORK_MAIN["Work on main package"]
    WORK_INT["Work on integration<br/>(integrations/python/zep_autogen/)"]
    
    RUN_MAIN["uv run pytest"]
    RUN_INT["uv run --project integrations/python/zep_autogen pytest"]
    
    MAKE_CMD["make pre-commit<br/>(lint, test, type-check)"]
    
    COMMIT["git commit"]
    PR["Create pull request"]
    
    CI["GitHub Actions<br/>(test-integrations.yml)"]
    
    DEV --> CLONE
    CLONE --> SYNC
    SYNC --> ACTIVATE
    ACTIVATE --> WORK_MAIN
    ACTIVATE --> WORK_INT
    
    WORK_MAIN --> RUN_MAIN
    WORK_INT --> RUN_INT
    WORK_INT --> MAKE_CMD
    
    MAKE_CMD --> COMMIT
    COMMIT --> PR
    PR --> CI
```

Sources: [README.md:70-117](), [integrations/python/zep_autogen/Makefile:1-72]()

### Project-Specific Commands

When working on a specific integration package, use the `--project` flag:

```bash
# Add dependency to specific integration
uv add --project integrations/python/zep_autogen <package>

# Run tests for specific integration
uv run --project integrations/python/zep_autogen pytest

# Work in integration directory
cd integrations/python/zep_autogen
make pre-commit  # Run all development checks
```

Sources: [README.md:111-117]()

---

## Asset Organization

The `assets/` directory contains brand assets and images used throughout the repository and documentation.

```mermaid
graph LR
    ASSETS["assets/"]
    
    LOGO_SVG["zep-logo-icon-gradient-rgb.svg<br/>(brand logo)"]
    
    ASSETS --> LOGO_SVG
```

Sources: [assets/zep-logo-icon-gradient-rgb.svg:1-29]()

The logo is referenced in documentation and README files:
- Format: SVG (scalable vector graphics)
- Colors: Gradient from `#4226a8` (blue) to `#d3479b` (pink)
- Usage: Repository header, documentation branding

Sources: [assets/zep-logo-icon-gradient-rgb.svg:13-16](), [README.md:1-5]()