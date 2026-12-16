<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 14 Development Tools · fetched 2026-11-12 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [jesse/controllers/auth_controller.py](jesse/controllers/auth_controller.py)
- [jesse/controllers/lsp_controller.py](jesse/controllers/lsp_controller.py)
- [jesse/controllers/strategy_controller.py](jesse/controllers/strategy_controller.py)
- [jesse/indicators/cvi.py](jesse/indicators/cvi.py)
- [jesse/indicators/ema.py](jesse/indicators/ema.py)
- [jesse/indicators/linearreg_angle.py](jesse/indicators/linearreg_angle.py)
- [jesse/indicators/linearreg_intercept.py](jesse/indicators/linearreg_intercept.py)
- [jesse/indicators/linearreg_slope.py](jesse/indicators/linearreg_slope.py)
- [jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so](jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so)
- [jesse/services/auth.py](jesse/services/auth.py)
- [jesse/services/env.py](jesse/services/env.py)
- [jesse/services/lsp.py](jesse/services/lsp.py)
- [jesse/services/strategy_handler/ExampleStrategy/__init__.py](jesse/services/strategy_handler/ExampleStrategy/__init__.py)
- [jesse/services/strategy_handler/__init__.py](jesse/services/strategy_handler/__init__.py)
- [jesse/strategies/TestWithoutCancelMethod/__init__.py](jesse/strategies/TestWithoutCancelMethod/__init__.py)
- [tests/test_lsp.py](tests/test_lsp.py)

</details>



This section documents the auxiliary systems that support strategy development, environment consistency, and code quality. Jesse provides a specialized Language Server for IDE integration, a comprehensive API for strategy lifecycle management, and a robust CI/CD pipeline to ensure stability across multiple platforms.

## Python Language Server (LSP)

Jesse includes a built-in manager for the Python Language Server (LSP), which provides IDE-like features (autocompletion, diagnostics, formatting) specifically tailored for strategy development. The system automatically detects the host platform and architecture to download the correct binary from the [jesse-ai/python-language-server](https://github.com/jesse-ai/python-language-server) repository.

**LSP Management Architecture:**

```mermaid
graph TD
    "LSP_Manager[jesse/services/lsp.py]" --> "Detect[platform.system]"
    "LSP_Manager[jesse/services/lsp.py]" --> "VersionCheck[_get_lsp_version]"
    "VersionCheck[_get_lsp_version]" --> "GitHub[LSP_RELEASE_URL]"
    "GitHub[LSP_RELEASE_URL]" -- "New Version Available" --> "Updater[install_lsp_server]"
    "Updater[install_lsp_server]" --> "Binary[jesse/lsp/]"
    
    "LSP_Controller[jesse/controllers/lsp_controller.py]" --> "Config[get_lsp_config]"
    "Config[get_lsp_config]" -- "Returns" --> "JSON[Port/Path/Formatting]"
```

The LSP runs on a default port of `9001` [jesse/services/lsp.py:11]() and its configuration is exposed via the `lsp-config` endpoint [jesse/controllers/lsp_controller.py:8-11]().

For details, see [Python Language Server](#14.1).

Sources: [jesse/services/lsp.py:11-46](), [jesse/controllers/lsp_controller.py:8-24]()

## Strategy Management API

The Strategy Management system provides a RESTful interface for the full lifecycle of a trading strategy. This includes generating new strategies from a standard template, saving modifications, forking existing code, and importing curated strategies directly from the `jesse.trade` platform.

**Strategy Lifecycle Flow:**

```mermaid
graph LR
    "API[jesse/controllers/strategy_controller.py]" --> "Handler[jesse/services/strategy_handler/__init__.py]"
    "Handler[jesse/services/strategy_handler/__init__.py]" --> "Template[ExampleStrategy]"
    "Template[ExampleStrategy]" -- "generate()" --> "NewStrat[strategies/{name}/__init__.py]"
    "Handler[jesse/services/strategy_handler/__init__.py]" -- "save_strategy()" --> "FS[File System]"
    "API[jesse/controllers/strategy_controller.py]" -- "index_jesse_trade_strategies()" --> "Remote[JESSE_API2_URL]"
```

Key operations:
- **Generation**: Creates a new directory structure based on `ExampleStrategy` [jesse/services/strategy_handler/__init__.py:6-36]().
- **Persistence**: Strategies are stored as Python packages within the `strategies/` directory [jesse/services/strategy_handler/__init__.py:76-92]().
- **Remote Integration**: Users can browse and download strategies from the central Jesse repository [jesse/controllers/strategy_controller.py:106-150]().

For details, see [Strategy Management API](#14.2).

Sources: [jesse/controllers/strategy_controller.py:22-104](), [jesse/services/strategy_handler/__init__.py:6-184]()

## Testing and CI/CD

Jesse maintains high code quality through a rigorous automated testing suite and a multi-platform CI/CD pipeline. The framework is tested against a matrix of Python versions (3.10 through 3.13) and operating systems (Linux, macOS, Windows).

### Continuous Integration Workflow
The primary workflow, defined in `.github/workflows/python-package.yml`, performs the following steps on every push to `master`:
1. **Matrix Setup**: Spawns runners for `ubuntu-latest`, `macos-latest`, and `windows-latest` [python-package.yml:21-29]().
2. **Dependency Installation**: Upgrades `pip` and installs requirements, including the Jesse package in editable mode [python-package.yml:46-51]().
3. **Execution**: Runs the full test suite using `pytest` [python-package.yml:57]().

### Dockerized Environment
A `Dockerfile` is provided to ensure a consistent environment for both development and testing. It supports a `TEST_BUILD` argument to toggle the inclusion of testing tools like `pytest-cov` [Dockerfile:1-31]().

For details, see [Testing and CI/CD](#14.3).

Sources: [.github/workflows/python-package.yml:19-58](), [Dockerfile:1-31](), [jesse/services/env.py:11-25]()

---

