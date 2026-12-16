<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 9 Dependencies and Environment · fetched 2026-11-16 -->

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document describes the dependency management system, runtime and development dependencies, and the package environment configuration for Windows-MCP. It covers the dependency specification in `pyproject.toml`, the lock file mechanism via `uv.lock`, and the relationship between dependencies and system components.

For information about installing and running Windows-MCP, see [Installation Methods](#2.1). For configuration of the package itself, see [Package Configuration](#8.1).

## Package Manager and Build System

Windows-MCP uses **uv** as its package manager and build toolchain. The project uses `setuptools` as the build backend, as specified in [pyproject.toml:56-58]().

```mermaid
graph TB
    subgraph "Package Definition"
        PyProject["pyproject.toml<br/>Package metadata<br/>Dependencies<br/>Build config"]
    end
    
    subgraph "Package Manager"
        UV["uv<br/>Package installer<br/>Dependency resolver<br/>Lock file manager"]
    end
    
    subgraph "Build Backend"
        Setuptools["setuptools<br/>Build package<br/>Generate distributions"]
    end
    
    subgraph "Lock File"
        UVLock["uv.lock<br/>Locked versions<br/>Transitive deps<br/>Hashes"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI Registry<br/>windows-mcp package"]
        Wheel["Built Distributions<br/>.whl files"]
    end
    
    PyProject --> UV
    PyProject --> Setuptools
    UV --> UVLock
    UV --> PyPI
    Setuptools --> Wheel
    UVLock -.locks.-> PyPI
    
    style PyProject fill:#f9f9f9
    style UVLock fill:#f9f9f9
```

**Sources:** [pyproject.toml:56-58]()

### Installation Commands

| Method | Command | Use Case |
|--------|---------|----------|
| Global Install | `uvx windows-mcp` | Run latest version without installation |
| Local Install | `uv pip install windows-mcp` | Install to current environment |
| Development | `uv run windows-mcp` | Run from source using script entry point |
| Build | `uv build` | Create distribution packages |

**Sources:** [pyproject.toml:53-54]()

## Runtime Dependencies

The project requires Python 3.13 or higher, as specified in [pyproject.toml:11](). Runtime dependencies are categorized by their role in the system architecture.

### Core Framework Dependencies

```mermaid
graph LR
    subgraph "Entry Point"
        Main["__main__.py<br/>main()"]
    end
    
    subgraph "MCP Framework"
        FastMCP["fastmcp>=3.0<br/>FastMCP server factory"]
    end
    
    subgraph "CLI Framework"
        Click["click>=8.2.1<br/>CLI argument parsing"]
    end
    
    subgraph "Configuration"
        Platformdirs["platformdirs>=4.3.8<br/>OS-specific config paths"]
    end
    
    Main --> FastMCP
    Main --> Click
    FastMCP --> Platformdirs
    
    style FastMCP fill:#f9f9f9
    style Click fill:#f9f9f9
```

**Sources:** [pyproject.toml:21-39](), [uv.lock:1-3]()

### Windows Automation Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `comtypes` | >=1.4.15 | COM interface bindings for `IUIAutomation` |
| `pywin32` | >=311 | Win32 API access (`user32`, `kernel32`, registry) |
| `psutil` | >=7.0.0 | Process management and system utilities |
| `dxcam` | >=0.3.0 | High-performance screen capture |

**Sources:** [pyproject.toml:23-34]()

The Windows automation stack relies heavily on COM interop through `comtypes`:

```mermaid
graph TB
    subgraph "Python Layer"
        UIAWrapper["_AutomationClient<br/>src/windows_mcp/uia/core.py"]
        VDMWrapper["VirtualDesktopManager<br/>src/windows_mcp/vdm/core.py"]
    end
    
    subgraph "COM Interop"
        Comtypes["comtypes library<br/>COM type generation"]
    end
    
    subgraph "Win32 Layer"
        PyWin32["pywin32 library<br/>Win32 API access"]
        Psutil["psutil library<br/>Process queries"]
    end
    
    subgraph "Windows APIs"
        IUIAutomation["IUIAutomation COM API"]
        Win32API["Win32 APIs"]
    end
    
    UIAWrapper --> Comtypes
    VDMWrapper --> PyWin32
    UIAWrapper --> Psutil
    
    Comtypes --> IUIAutomation
    PyWin32 --> Win32API
    Psutil --> Win32API
    
    style Comtypes fill:#f9f9f9
    style PyWin32 fill:#f9f9f9
```

**Sources:** [pyproject.toml:23-34]()

### UI Processing Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `pillow` | >=11.2.1 | Screenshot capture and image manipulation |
| `markdownify` | >=1.1.0 | HTML to Markdown conversion for browser DOM |
| `pygments` | >=2.20.0 | Syntax highlighting for code snippets |

**Sources:** [pyproject.toml:27-32]()

### String Matching Dependencies

The system uses fuzzy matching for UI element identification:

| Dependency | Version | Use Case |
|-----------|---------|----------|
| `fuzzywuzzy` | >=0.18.0 | String similarity for tool parameter matching |
| `thefuzz` | >=0.22.1 | Modern fuzzy matching fork |
| `python-levenshtein` | >=0.27.1 | C-optimized Levenshtein for performance |

**Sources:** [pyproject.toml:26-37]()

### Analytics and Telemetry Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `posthog` | >=7.4.0 | Event tracking and usage analytics |
| `uuid7` | >=0.1.0 | Time-ordered UUIDs for session tracking |

**Sources:** [pyproject.toml:30-38]()

## Development Dependencies

Development dependencies are specified in the optional `dev` extra in [pyproject.toml:41-46]().

### Code Quality and Testing

- **Ruff**: Configured for linting and formatting with a line length of 100 [pyproject.toml:63-65]().
- **Pytest**: Used with `pytest-asyncio` for asynchronous test support [pyproject.toml:44-45]().

**Sources:** [pyproject.toml:41-46](), [pyproject.toml:63-72]()

## Dependency Lock File

The `uv.lock` file ensures reproducible builds by pinning every dependency and its sub-dependencies to specific versions and hashes [uv.lock:1-15]().

### Reproducible Build Benefits
- **Locked Versions**: Ensures all developers use identical package versions.
- **Integrity**: SHA256 hashes verify that packages haven't been tampered with [uv.lock:12]().
- **Transitive Closure**: Includes the entire dependency tree, including `fastmcp` requirements like `starlette` and `pydantic`.

For details on specific runtime requirements, see [Package Dependencies](#9.1).
For details on setting up the dev environment, see [Development Setup](#9.2).

---

