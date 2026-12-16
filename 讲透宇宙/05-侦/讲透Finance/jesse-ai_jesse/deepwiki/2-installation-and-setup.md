<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [jesse/controllers/lsp_controller.py](jesse/controllers/lsp_controller.py)
- [jesse/indicators/cvi.py](jesse/indicators/cvi.py)
- [jesse/indicators/ema.py](jesse/indicators/ema.py)
- [jesse/indicators/linearreg_angle.py](jesse/indicators/linearreg_angle.py)
- [jesse/indicators/linearreg_intercept.py](jesse/indicators/linearreg_intercept.py)
- [jesse/indicators/linearreg_slope.py](jesse/indicators/linearreg_slope.py)
- [jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so](jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so)
- [jesse/services/env.py](jesse/services/env.py)
- [jesse/services/lsp.py](jesse/services/lsp.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_lsp.py](tests/test_lsp.py)

</details>



## Purpose and Scope

This document provides a technical guide for installing Jesse, managing its dependencies, and configuring the environment for various execution modes. It details the internal configuration architecture, the setup of external infrastructure (PostgreSQL, Redis), and the automated installation of the Python Language Server (LSP).

---

## System Requirements and Installation

Jesse is a Python-based framework requiring a modern environment to support its high-performance trading operations.

| Requirement | Specification |
|-------------|---------------|
| Python Version | >= 3.10 |
| Operating System | OS Independent (Linux, macOS, Windows) |
| Architecture | x86_64, arm64 (Apple Silicon), aarch64 |
| Database | PostgreSQL (via `psycopg2-binary`) |
| Cache/PubSub | Redis (via `redis` and `aioredis`) |

**Sources:** [setup.py:37-42](), [requirements.txt:7,19-20]()

### Installation Methods

#### Standard Installation
The framework is installed via `pip`. The `setup.py` script defines the `jesse` command as a console entry point.

```bash
pip install jesse
```

**Sources:** [setup.py:33-36]()

#### Docker Environment
A `Dockerfile` is provided for containerized environments, utilizing `python:3.11-slim-bullseye` as the base image. It installs system-level dependencies like `build-essential` and `libssl-dev` before installing the Python package in editable mode.

**Sources:** [Dockerfile:1-23]()

---

## Dependency Architecture

Jesse relies on a diverse set of libraries for data science, optimization, and real-time communication.

```mermaid
graph TD
    subgraph "Core Execution"
        [jesse-rust]
        [numpy]
        [pandas]
        [arrow]
    end

    subgraph "Infrastructure"
        [peewee] --> [PostgreSQL]
        [redis] --> [PubSub/Cache]
        [aioredis] --> [Async_Ops]
    end

    subgraph "Web & API"
        [fastapi]
        [uvicorn]
        [websockets]
    end

    subgraph "AI & Optimization"
        [optuna]
        [ray]
        [mcp]
    end

    subgraph "LSP_Service"
        [jesse/services/lsp.py]
    end

    "CLI: jesse" --> "Core Execution"
    "CLI: jesse" --> "Infrastructure"
    "CLI: jesse" --> "Web & API"
    "CLI: jesse" --> "LSP_Service"
```

### Key Dependencies
*   **Performance**: `jesse-rust==1.1.0` provides high-speed computational components. [requirements.txt:34]()
*   **Optimization**: `optuna~=4.2.0` for hyperparameter tuning and `ray` for distributed execution. [requirements.txt:29-30]()
*   **Real-time**: `fastapi` and `uvicorn` power the dashboard API, while `websockets` and `aioredis` handle live data streams. [requirements.txt:19-23]()
*   **AI Integration**: `mcp==1.26.0` (Model Context Protocol) enables AI agents to interface with the framework. [requirements.txt:35]()

**Sources:** [requirements.txt:1-40]()

---

## Environment Configuration

Jesse uses a centralized configuration system that combines default values, environment variables, and project-specific settings.

### Environment Variables (`.env`)
The `jesse/services/env.py` module manages the loading of sensitive data and environment-specific flags.

*   **Project Detection**: The framework checks for a `.env` file within the local project directory. If missing, it terminates to prevent execution in an uninitialized environment. [jesse/services/env.py:26-46]()
*   **Unit Testing**: When `jh.is_unit_testing()` is true, the framework injects default mock values for PostgreSQL and Redis. [jesse/services/env.py:11-25]()

### Configuration Flow
The configuration is stored in a `config` dictionary and can be modified via `set_config()`.

| Section | Key Entities | Role |
|---------|--------------|------|
| `app` | `trading_mode`, `considering_timeframes` | Manages runtime state and active symbols. |
| `env` | `exchanges`, `logging`, `optimization` | Persistent environment settings (API keys, DB). |

**Sources:** [jesse/config.py:8-100](), [jesse/services/env.py:9-31]()

---

## Python Language Server (LSP) Setup

Jesse includes a dedicated service to manage a Python Language Server, which provides code intelligence for strategy development within the dashboard.

### Automated Lifecycle
The `jesse/services/lsp.py` module handles the detection, download, and installation of the LSP binary based on the host platform.

1.  **Platform Detection**: `_get_platform_package_name()` identifies the OS (Darwin, Linux, Windows) and architecture (x64, arm64). [jesse/services/lsp.py:19-46]()
2.  **Version Management**: It compares the local version stored in `jesse/lsp/VERSION` against the latest release on GitHub. [jesse/services/lsp.py:57-103]()
3.  **Installation**: `install_lsp_server()` downloads the appropriate archive, extracts it to the `JESSE_DIR/lsp` directory, and prepares the `start.sh` or `start.bat` script. [jesse/services/lsp.py:132-210]()

**Sources:** [jesse/services/lsp.py:11-210]()

---

## State and Storage Initialization

Upon startup, Jesse initializes internal state containers, specifically for market data.

### Candle Storage Setup
The `CandlesState` class manages the multi-timeframe storage using `DynamicNumpyArray`.

```mermaid
sequenceDiagram
    participant CLI as "jesse CLI"
    participant CS as "CandlesState"
    participant R as "router"
    participant DNA as "DynamicNumpyArray"

    CLI->>CS: init_storage(bucket_size=1000)
    CS->>R: Get all_formatted_routes
    loop For each route
        CS->>DNA: Create 1m storage (bucket_size, 6)
        loop For each considering_timeframe
            CS->>DNA: Create TF storage (total_bigger_timeframe, 6)
        end
    end
```

*   **Memory Allocation**: The storage for 1-minute candles is initialized with the specified `bucket_size`. Higher timeframes are allocated proportionally based on their ratio to the 1-minute timeframe. [jesse/store/state_candles.py:29-42]()
*   **Data Structure**: Each candle is stored as a row of 6 values (timestamp, open, close, high, low, volume) in a `DynamicNumpyArray`. [jesse/store/state_candles.py:35,41]()

**Sources:** [jesse/store/state_candles.py:10-42]()

---

## Static Assets and Dashboard Setup

Jesse includes a pre-built Nuxt.js frontend located in `jesse/static/`.

*   **Entry Points**: The dashboard is served via `index.html`, with fallbacks for `200.html` and `404.html`. [jesse/static/index.html:1](), [jesse/static/200.html:1](), [jesse/static/404.html:1]()
*   **Asset Loading**: The frontend uses module preloading for optimized performance, loading core scripts from the `_nuxt/` directory. [jesse/static/index.html:3-4]()
*   **Color Mode**: A script in the header manages the "dark" vs "light" theme preference, persisting it in `localStorage`. [jesse/static/index.html:98]()

**Sources:** [jesse/static/index.html:1-98]()

---

