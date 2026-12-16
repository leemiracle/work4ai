<!-- source: DeepWiki mcp.deepwiki.com · repo rany2/edge-tts · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page documents the installation and setup process for `edge-tts`, a Python package that enables access to Microsoft Edge's text-to-speech service. It details the environment requirements, dependency tree, and configuration options.

## System Requirements

Before installing `edge-tts`, ensure your system meets the following requirements:

- **Python**: Version 3.7 or newer [setup.cfg:21-21]().
- **Operating System**: Cross-platform (Windows, macOS, Linux) [setup.cfg:15-15]().
- **Internet Connection**: Required to communicate with the Microsoft Edge TTS WebSocket endpoint.

## Installation Methods

### Using pip

The standard way to install `edge-tts` is from PyPI:

```bash
pip install edge-tts
```

This command installs the library and registers the console scripts [setup.cfg:27-30]().

### Development Installation

To install the package for development purposes, including tools for linting and type checking:

```bash
git clone https://github.com/rany2/edge-tts
cd edge-tts
pip install -e ".[dev]"
```

Sources: [setup.cfg:32-37]()

## Dependencies and Package Structure

The project separates metadata (in `setup.cfg`) from dependency declarations (in `setup.py`) to support GitHub's dependency graph [setup.cfg:22-22](), [setup.py:3-4]().

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `aiohttp` | `>=3.8.0, <4.0.0` | Asynchronous WebSocket and HTTP communication [setup.py:7-7](). |
| `certifi` | `>=2023.11.17` | SSL certificate verification [setup.py:8-8](). |
| `tabulate` | `>=0.4.4, <1.0.0` | Formatting voice lists in the CLI [setup.py:9-9](). |
| `typing-extensions` | `>=4.1.0, <5.0.0` | Type hint compatibility for Python 3.7+ [setup.py:10-10](). |

### Optional Dev Dependencies

The `dev` extra includes tools used for maintaining code quality:
- `black`: Code formatting.
- `isort`: Import sorting.
- `mypy`: Static type checking.
- `pylint`: Code linting.
- `types-tabulate`: Type stubs for the tabulate library.

Sources: [setup.cfg:32-38]()

### Code Entity Mapping: Installation to Entry Points

The following diagram maps the installation configuration to the actual Python entry points executed when running the CLI tools.

```mermaid
graph TD
    subgraph "setup.cfg [options.entry_points]"
        ETTS_ENTRY["'edge-tts'"]
        EPLAY_ENTRY["'edge-playback'"]
    end

    subgraph "Code Entity Space"
        ETTS_MAIN["edge_tts.__main__.main()"]
        EPLAY_MAIN["edge_playback.__main__._main()"]
    end

    subgraph "External Requirements"
        PY_REQ["python_requires >= 3.7"]
        AIO["aiohttp"]
        TAB["tabulate"]
    end

    ETTS_ENTRY -- "points to" --> ETTS_MAIN
    EPLAY_ENTRY -- "points to" --> EPLAY_MAIN
    ETTS_MAIN -- "uses" --> PY_REQ
    ETTS_MAIN -- "uses" --> AIO
    ETTS_MAIN -- "uses" --> TAB
```

Sources: [setup.cfg:21-30](), [setup.py:6-11]()

## Proxy Configuration

The `edge-tts` library utilizes `aiohttp` for its WebSocket connections. To configure a proxy, you must set the standard environment variables recognized by `aiohttp`:

- `HTTP_PROXY`
- `HTTPS_PROXY`

The `Communicate` class handles the underlying connection. When the CLI or API is used, `aiohttp` will automatically look for these environment variables to route traffic through your proxy server.

## Internal Component Layout

The following diagram bridges the high-level installation components to the internal file structure and their roles.

```mermaid
graph LR
    subgraph "Project Root"
        S_CFG["setup.cfg"]
        S_PY["setup.py"]
    end

    subgraph "src/ Directory"
        subgraph "edge_tts/"
            E_VER["version.py"]
            E_MAIN["__main__.py"]
        end
        subgraph "edge_playback/"
            P_MAIN["__main__.py"]
        end
    end

    S_CFG -- "Reads version from" --> E_VER
    S_CFG -- "Defines CLI for" --> E_MAIN
    S_CFG -- "Defines CLI for" --> P_MAIN
    S_PY -- "Defines deps for" --> E_MAIN
```

Sources: [setup.cfg:3-3](), [setup.cfg:19-30](), [setup.py:4-12]()

## Verification

To verify the installation was successful, check the version and ensure the entry points are reachable:

1. **Version Check**:
   ```bash
   edge-tts --version
   ```
   This invokes `edge_tts.__main__.main()` which retrieves the version from `edge_tts.version.__version__` [setup.cfg:3-3](), [setup.cfg:29-29]().

2. **Dependency Check**:
   Run the list voices command to ensure `aiohttp` and `tabulate` are working:
   ```bash
   edge-tts --list-voices
   ```

Sources: [setup.cfg:27-30](), [setup.py:6-11]()

---

