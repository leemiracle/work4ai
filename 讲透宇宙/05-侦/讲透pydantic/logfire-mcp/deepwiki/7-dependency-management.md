<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 7 Dependency Management · fetched 2026-11-25 -->

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document explains the dependency management system used by logfire-mcp, which relies on the modern Python package manager `uv` for both runtime and development dependencies. The system ensures reproducible builds through lock files and dynamic versioning through Git history.

For information about the development environment setup and using these dependencies in practice, see [Development Environment Setup](#6.1). For details about the CI/CD pipeline that validates and publishes these dependencies, see [CI/CD and Publishing](#8).

---

## Overview

The logfire-mcp project uses `uv` as its primary dependency manager, configured through [pyproject.toml:1-81](). The system manages three distinct categories of dependencies:

1. **Build dependencies** - Required to build the package itself
2. **Runtime dependencies** - Required to run the MCP server
3. **Development dependencies** - Required for testing, linting, and development workflows

All dependencies are locked in `uv.lock` to ensure reproducible installations across environments and contributors.

**Dependency Management Architecture**

```mermaid
graph TB
    subgraph "Source Configuration"
        PYPROJECT["pyproject.toml"]
        BUILD_SYSTEM["[build-system]"]
        RUNTIME["[project.dependencies]"]
        DEV["[dependency-groups.dev]"]
    end
    
    subgraph "Package Managers"
        UV["uv package manager"]
        PIP["pip (fallback)"]
    end
    
    subgraph "Resolution"
        RESOLVE["Dependency Resolution"]
        LOCK["uv.lock file"]
    end
    
    subgraph "Build System"
        HATCHLING["hatchling"]
        UV_DYN["uv-dynamic-versioning"]
        GIT["Git history"]
    end
    
    subgraph "Installed Dependencies"
        RT_INSTALLED["Runtime packages:<br/>logfire, mcp, python-dotenv"]
        DEV_INSTALLED["Dev packages:<br/>ruff, pyright, pytest-recording"]
    end
    
    PYPROJECT --> BUILD_SYSTEM
    PYPROJECT --> RUNTIME
    PYPROJECT --> DEV
    
    BUILD_SYSTEM --> HATCHLING
    BUILD_SYSTEM --> UV_DYN
    GIT --> UV_DYN
    
    RUNTIME --> UV
    DEV --> UV
    UV --> RESOLVE
    RESOLVE --> LOCK
    
    LOCK --> RT_INSTALLED
    LOCK --> DEV_INSTALLED
    
    HATCHLING -.->|build backend| UV
    UV_DYN -.->|dynamic version| HATCHLING
```

**Sources:** [pyproject.toml:1-81]()

---

## Build System Configuration

The build system is configured in [pyproject.toml:1-11]() and uses two primary tools:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `hatchling` | Build backend for creating wheels and source distributions | [pyproject.toml:3]() |
| `uv-dynamic-versioning` | Generates PEP 440 compliant versions from Git history | [pyproject.toml:8-11]() |

### Dynamic Versioning

The project uses `uv-dynamic-versioning` to automatically generate version numbers based on Git tags and commits. This eliminates manual version management and ensures versions follow semantic versioning principles.

**Configuration:**
- **VCS source:** Git ([pyproject.toml:9]())
- **Style:** PEP 440 compliant ([pyproject.toml:10]())
- **Bump:** Enabled to automatically increment versions ([pyproject.toml:11]())

The dynamic version is declared in [pyproject.toml:15]() where `version` is listed in the `dynamic` array, instructing the build system to generate it at build time rather than storing it statically.

**Build System Flow**

```mermaid
sequenceDiagram
    participant USER as "Developer/CI"
    participant UV as "uv build"
    participant HATCH as "hatchling"
    participant VERSIONPLUG as "uv-dynamic-versioning"
    participant GIT as "Git Repository"
    participant ARTIFACTS as "Build Artifacts"
    
    USER->>UV: "uv build"
    UV->>HATCH: Invoke build backend
    HATCH->>VERSIONPLUG: Request version
    VERSIONPLUG->>GIT: Query tags and commits
    GIT-->>VERSIONPLUG: Latest tag + commit count
    VERSIONPLUG-->>HATCH: PEP 440 version string
    HATCH->>HATCH: Build wheel with version
    HATCH->>HATCH: Build sdist with version
    HATCH-->>ARTIFACTS: "logfire_mcp-{version}-py3-none-any.whl"
    HATCH-->>ARTIFACTS: "logfire_mcp-{version}.tar.gz"
    ARTIFACTS-->>USER: Distributable packages
```

**Sources:** [pyproject.toml:1-11](), [pyproject.toml:15]()

---

## Runtime Dependencies

Runtime dependencies are declared in [pyproject.toml:33]() and represent the minimal set of packages required to run the logfire-mcp server. The project requires Python 3.11 or higher ([pyproject.toml:22]()).

### Core Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `logfire` | `>=3.7.1` | Pydantic Logfire SDK for API authentication and client functionality |
| `mcp[cli]` | `>=1.10.0` | Model Context Protocol framework with CLI extras for stdio transport |
| `python-dotenv` | `>=1.1.1` | Environment variable loading from `.env` files |

**Dependency Purposes:**

1. **logfire (>=3.7.1):** Provides the `AsyncLogfireQueryClient` used in [logfire_mcp/main.py]() for querying the Logfire platform APIs. The version constraint ensures compatibility with the query interface and authentication mechanisms.

2. **mcp[cli] (>=1.10.0):** Supplies the `FastMCP` framework and stdio transport capabilities. The `[cli]` extras include the necessary components for running as a stdio-based MCP server that communicates with clients like Cursor and Claude Desktop.

3. **python-dotenv (>=1.1.1):** Enables automatic loading of environment variables from `.env` files, simplifying configuration management for read tokens and base URLs.

**Runtime Dependency Graph**

```mermaid
graph LR
    subgraph "logfire-mcp Application"
        MAIN["logfire_mcp/__main__.py"]
        FACTORY["logfire_mcp/main.py<br/>app_factory()"]
        TOOLS["Tool implementations"]
    end
    
    subgraph "Runtime Dependencies"
        LOGFIRE["logfire>=3.7.1<br/>AsyncLogfireQueryClient"]
        MCP["mcp[cli]>=1.10.0<br/>FastMCP framework"]
        DOTENV["python-dotenv>=1.1.1<br/>load_dotenv()"]
    end
    
    subgraph "External Services"
        API["Logfire REST APIs"]
    end
    
    MAIN --> DOTENV
    MAIN --> FACTORY
    FACTORY --> MCP
    FACTORY --> LOGFIRE
    TOOLS --> LOGFIRE
    LOGFIRE --> API
    
    MCP -.->|"provides FastMCP class"| FACTORY
    DOTENV -.->|"loads LOGFIRE_READ_TOKEN"| MAIN
    LOGFIRE -.->|"HTTP client"| TOOLS
```

**Sources:** [pyproject.toml:22](), [pyproject.toml:33]()

---

## Development Dependencies

Development dependencies are defined in the `[dependency-groups.dev]` section at [pyproject.toml:43-51](). These packages are not installed when users install logfire-mcp via `uvx` or `pip`, but are required for contributors working on the codebase.

### Development Dependency Breakdown

| Package | Version Constraint | Primary Use Case |
|---------|-------------------|------------------|
| `devtools` | `>=0.12.2` | Debugging utilities and development helpers |
| `inline-snapshot[black]` | `>=0.24.0` | Snapshot testing with inline code formatting |
| `jinja2` | `>=3.1.6` | README template generation from [README.md.jinja]() |
| `pyright` | `>=1.1.403` | Static type checking for Python code |
| `pytest-recording` | `>=0.13.4` | VCR cassette recording for HTTP request mocking |
| `ruff` | (no constraint) | Linting and code formatting |

### Tool Integration

**Code Quality Tools Configuration**

```mermaid
graph TB
    subgraph "Development Tools"
        RUFF["ruff"]
        PYRIGHT["pyright"]
        PYTEST["pytest"]
        JINJA["jinja2"]
    end
    
    subgraph "Configuration Sources"
        PYPROJECT_RUFF["[tool.ruff]<br/>pyproject.toml:53-73"]
        PYPROJECT_SNAPSHOT["[tool.inline-snapshot]<br/>pyproject.toml:75-80"]
        PRECOMMIT[".pre-commit-config.yaml"]
    end
    
    subgraph "Source Code"
        PY_FILES["logfire_mcp/*.py"]
        TEST_FILES["tests/*.py"]
        README_JINJA["README.md.jinja"]
    end
    
    subgraph "Outputs"
        FORMATTED["Formatted code"]
        TYPE_ERRORS["Type errors"]
        TEST_RESULTS["Test results"]
        README["README.md"]
    end
    
    PYPROJECT_RUFF --> RUFF
    PRECOMMIT --> RUFF
    PRECOMMIT --> PYRIGHT
    PYPROJECT_SNAPSHOT --> PYTEST
    
    PY_FILES --> RUFF
    PY_FILES --> PYRIGHT
    TEST_FILES --> PYTEST
    README_JINJA --> JINJA
    
    RUFF --> FORMATTED
    PYRIGHT --> TYPE_ERRORS
    PYTEST --> TEST_RESULTS
    JINJA --> README
```

**Sources:** [pyproject.toml:43-51]()

### Ruff Configuration

Ruff serves as both the linter and formatter for the project. Its configuration in [pyproject.toml:53-73]() includes:

- **Line length:** 120 characters ([pyproject.toml:54]())
- **Enabled rule sets:** Quote consistency (Q), unused noqa comments (RUF100), complexity checks (C90), modern Python upgrades (UP), import sorting (I), and banned imports (TID251) ([pyproject.toml:57-65]())
- **Quote style:** Single quotes for inline strings, double quotes for multiline ([pyproject.toml:67]())
- **Import formatting:** Combined as-imports enabled ([pyproject.toml:68]())

### Inline Snapshot Integration

The `inline-snapshot` tool is configured to use `ruff` for formatting snapshot code ([pyproject.toml:76]()). Two convenience shortcuts are defined:

- **snap-fix:** Create and fix snapshots ([pyproject.toml:79]())
- **snap:** Create snapshots only ([pyproject.toml:80]())

**Sources:** [pyproject.toml:53-80]()

---

## Lock File and Reproducibility

The `uv.lock` file (not shown in sources but referenced in system diagrams) provides deterministic dependency resolution. When contributors or CI systems run `uv sync`, they receive identical dependency versions, ensuring:

1. **Consistent testing environments** across developer machines and CI runners
2. **Reproducible builds** that match the exact versions tested during development
3. **Transitive dependency locking** including sub-dependencies of declared packages

### Lock File Workflow

**Dependency Resolution Process**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant PYPROJECT as "pyproject.toml"
    participant UV as "uv resolver"
    participant LOCK as "uv.lock"
    participant VENV as "Virtual Environment"
    
    Note over DEV,LOCK: Initial Setup or Dependency Addition
    
    DEV->>PYPROJECT: Add/modify dependency
    DEV->>UV: "uv lock"
    UV->>PYPROJECT: Read dependencies
    UV->>UV: Resolve full dependency tree
    UV->>LOCK: Write locked versions
    
    Note over DEV,VENV: Installation
    
    DEV->>UV: "uv sync"
    UV->>LOCK: Read locked versions
    UV->>VENV: Install exact versions
    VENV-->>DEV: Ready environment
    
    Note over DEV,VENV: Reproducing Environment
    
    DEV->>UV: "uv sync" (on different machine)
    UV->>LOCK: Read same locked versions
    UV->>VENV: Install identical packages
    VENV-->>DEV: Identical environment
```

### Updating Dependencies

To update dependencies while maintaining the lock file:

```bash
# Update all dependencies to latest compatible versions
uv lock --upgrade

# Update specific package only
uv lock --upgrade-package logfire

# Sync environment after lock update
uv sync
```

**Sources:** Referenced in high-level architecture diagrams

---

## Dependency Version Constraints

The project uses minimal version constraints ([pyproject.toml:33]()) rather than pinning exact versions, following best practices for library distribution:

### Runtime Constraint Strategy

| Constraint Type | Example | Rationale |
|----------------|---------|-----------|
| Lower bound only | `>=3.7.1` | Ensures minimum required features while allowing bug fixes |
| No upper bound | No `<4.0` constraints | Avoids blocking users from getting security updates |

This strategy allows:
- Users to receive security patches without waiting for logfire-mcp updates
- Compatibility with other packages that depend on newer versions
- Flexibility in dependency resolution in larger applications

### Python Version Requirement

The project requires Python 3.11 or higher ([pyproject.toml:22]()), supporting Python 3.11, 3.12, and 3.13 as declared in the classifiers ([pyproject.toml:29-31]()). This requirement is driven by:

- Modern async/await features used in `AsyncLogfireQueryClient`
- Type annotation features leveraged throughout the codebase
- Performance improvements in recent Python releases

**Sources:** [pyproject.toml:22](), [pyproject.toml:29-33]()

---

## Package Distribution Metadata

The dependency configuration includes package distribution metadata used when publishing to PyPI:

**Project Metadata Summary**

| Field | Value | Location |
|-------|-------|----------|
| Package name | `logfire-mcp` | [pyproject.toml:14]() |
| Authors | Marcelo Trylesinski, Samuel Colvin | [pyproject.toml:17-20]() |
| License | MIT | [pyproject.toml:23-24]() |
| Development status | Beta | [pyproject.toml:26]() |
| Entry point | `logfire-mcp` command | [pyproject.toml:36]() |

The entry point at [pyproject.toml:35-36]() defines the `logfire-mcp` console script that maps to `logfire_mcp.__main__:main`, enabling users to run the server via:

```bash
uvx logfire-mcp --read-token=<token>
```

**Sources:** [pyproject.toml:13-41]()

---

## Integration with Build and CI Systems

The dependency configuration integrates with multiple build and continuous integration systems:

**Build and CI Integration Flow**

```mermaid
graph TB
    subgraph "Source Control"
        GIT_COMMIT["Git commit"]
        PYPROJECT["pyproject.toml"]
        LOCK["uv.lock"]
    end
    
    subgraph "CI Pipeline"
        LINT_JOB["Lint job"]
        TEST_JOB["Test job<br/>Python 3.11-3.13"]
        BUILD_JOB["Build job"]
    end
    
    subgraph "Dependency Installation"
        UV_SYNC_LINT["uv sync<br/>(dev dependencies)"]
        UV_SYNC_TEST["uv sync<br/>(all dependencies)"]
        UV_BUILD["uv build"]
    end
    
    subgraph "Validation Steps"
        RUFF_CHECK["ruff check/format"]
        PYRIGHT_CHECK["pyright"]
        PYTEST_RUN["pytest"]
    end
    
    subgraph "Artifacts"
        WHEEL["Wheel file"]
        SDIST["Source distribution"]
    end
    
    GIT_COMMIT --> LINT_JOB
    GIT_COMMIT --> TEST_JOB
    
    LINT_JOB --> UV_SYNC_LINT
    TEST_JOB --> UV_SYNC_TEST
    
    PYPROJECT --> UV_SYNC_LINT
    PYPROJECT --> UV_SYNC_TEST
    LOCK --> UV_SYNC_LINT
    LOCK --> UV_SYNC_TEST
    
    UV_SYNC_LINT --> RUFF_CHECK
    UV_SYNC_LINT --> PYRIGHT_CHECK
    UV_SYNC_TEST --> PYTEST_RUN
    
    RUFF_CHECK --> BUILD_JOB
    PYRIGHT_CHECK --> BUILD_JOB
    PYTEST_RUN --> BUILD_JOB
    
    BUILD_JOB --> UV_BUILD
    PYPROJECT --> UV_BUILD
    
    UV_BUILD --> WHEEL
    UV_BUILD --> SDIST
```

The CI system (detailed in [CI/CD and Publishing](#8)) relies on the locked dependencies to ensure:

1. **Consistent linting** across all contributors using the same ruff version
2. **Reproducible test results** with identical dependency versions
3. **Reliable builds** with verified compatible dependency combinations

**Sources:** [pyproject.toml:1-81](), high-level architecture diagrams

---

