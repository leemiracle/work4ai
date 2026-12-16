<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 14 Logging System · fetched 2026-11-19 -->

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>



## Purpose and Scope

This document covers Streamlit's centralized logging system, which provides consistent log formatting, level management, and integration with the configuration system across the entire application. The logging system acts as a wrapper around Python's standard `logging` module, maintaining a registry of loggers and ensuring uniform behavior throughout the codebase.

The logging system is primarily defined in `lib/streamlit/logger.py` and provides the infrastructure used by every other module in the Streamlit backend to report status and errors.

## Architecture Overview

Streamlit's logging system centralizes all logging functionality through a single module that manages logger instances, formatting, and integration with external systems like Tornado.

### Core Logging Architecture

```mermaid
graph TB
    subgraph "Logger Registry [lib/streamlit/logger.py]"
        LOGGERS["_loggers: dict[str, logging.Logger]"]
        GLOBAL_LEVEL["_global_log_level: int"]
    end
    
    subgraph "Public API [lib/streamlit/logger.py]"
        GET_LOGGER["get_logger(name: str)"]
        SET_LEVEL["set_log_level(level: str | int)"]
        SETUP_FORMATTER["setup_formatter(logger: logging.Logger)"]
    end
    
    subgraph "Integration Layer"
        CONFIG_SYSTEM["streamlit.config<br/>logger.messageFormat"]
        TORNADO_INIT["init_tornado_logs()"]
        UPDATE_FORMATTER["update_formatter()"]
    end
    
    subgraph "Output Handlers"
        CONSOLE_HANDLER["logging.StreamHandler"]
        DEFAULT_FORMAT["DEFAULT_LOG_MESSAGE"]
    end
    
    GET_LOGGER --> LOGGERS
    GET_LOGGER --> GLOBAL_LEVEL
    GET_LOGGER --> SETUP_FORMATTER
    
    SET_LEVEL --> GLOBAL_LEVEL
    SET_LEVEL --> LOGGERS
    
    SETUP_FORMATTER --> CONFIG_SYSTEM
    SETUP_FORMATTER --> CONSOLE_HANDLER
    SETUP_FORMATTER --> DEFAULT_FORMAT
    
    TORNADO_INIT --> GET_LOGGER
    UPDATE_FORMATTER --> SETUP_FORMATTER
    
    CONFIG_SYSTEM --> UPDATE_FORMATTER
```

Sources: [lib/streamlit/logger.py:23-29](), [lib/streamlit/logger.py:32-58](), [lib/streamlit/logger.py:103-129]()

## Logger Registry and Management

### Logger Factory Function

The `get_logger()` function is the primary entry point for obtaining logger instances. It ensures that loggers are cached in the `_loggers` dictionary and configured with the current global settings.

```mermaid
flowchart TD
    START["get_logger(name) [lib/streamlit/logger.py:103]"]
    CHECK_CACHE{"name in _loggers?"}
    RETURN_CACHED["Return _loggers[name]"]
    CREATE_NEW["Create new logger instance"]
    CHECK_ROOT{"name == 'root'?"}
    STREAMLIT_LOGGER["logging.getLogger('streamlit')"]
    NAMED_LOGGER["logging.getLogger(name)"]
    CONFIGURE["Configure logger:<br/>- setLevel(_global_log_level)<br/>- propagate = False<br/>- setup_formatter(logger)"]
    STORE["_loggers[name] = logger"]
    RETURN_NEW["Return logger"]
    
    START --> CHECK_CACHE
    CHECK_CACHE -->|Yes| RETURN_CACHED
    CHECK_CACHE -->|No| CREATE_NEW
    CREATE_NEW --> CHECK_ROOT
    CHECK_ROOT -->|Yes| STREAMLIT_LOGGER
    NAMED_LOGGER --> CONFIGURE
    STREAMLIT_LOGGER --> CONFIGURE
    CHECK_ROOT -->|No| NAMED_LOGGER
    CONFIGURE --> STORE
    STORE --> RETURN_NEW
```

Sources: [lib/streamlit/logger.py:103-129]()

### Global Log Level Management

The system maintains a `_global_log_level` (defaulting to `logging.INFO`) that applies to all managed loggers. The `set_log_level()` function updates this global state and iterates through all cached loggers in `_loggers` to update their levels dynamically.

| Level String | Numeric Value | Implementation Detail |
|-------------|---------------|-----------------------|
| `"CRITICAL"` | `logging.CRITICAL` | Handled in [lib/streamlit/logger.py:38-39]() |
| `"ERROR"` | `logging.ERROR` | Handled in [lib/streamlit/logger.py:40-41]() |
| `"WARNING"` | `logging.WARNING` | Handled in [lib/streamlit/logger.py:42-43]() |
| `"INFO"` | `logging.INFO` | Handled in [lib/streamlit/logger.py:44-45]() |
| `"DEBUG"` | `logging.DEBUG` | Handled in [lib/streamlit/logger.py:46-47]() |

If an undefined log level is provided, the system logs a critical error and calls `sys.exit(1)`.

Sources: [lib/streamlit/logger.py:29-58]()

## Formatter Configuration and Integration

### Config System Integration

The logging system integrates with Streamlit's configuration system (`streamlit.config`) to allow customizable log message formatting via the `logger.messageFormat` option.

To prevent circular imports and infinite loops during initialization (since the config system itself might need a logger), `setup_formatter` performs a check on `config._config_options`.

```mermaid
sequenceDiagram
    participant Logger as setup_formatter() [lib/streamlit/logger.py:60]
    participant Config as streamlit.config
    participant Handler as logging.StreamHandler
    participant Formatter as logging.Formatter
    
    Logger->>Logger: Remove existing streamlit_console_handler
    Logger->>Handler: Create new StreamHandler()
    Logger->>Config: Check if _config_options is initialized [lib/streamlit/logger.py:69]()
    
    alt config._config_options is present
        Config->>Logger: get_option("logger.messageFormat") [lib/streamlit/logger.py:70]()
    else config._config_options is None
        Logger->>Logger: Use DEFAULT_LOG_MESSAGE [lib/streamlit/logger.py:72]()
    end
    
    Logger->>Formatter: Create Formatter(fmt=message_format) [lib/streamlit/logger.py:75]()
    Logger->>Formatter: Set default_msec_format = "%s.%03d" [lib/streamlit/logger.py:79]()
    Logger->>Handler: setFormatter(formatter) [lib/streamlit/logger.py:80]()
    Logger->>Logger: Add handler to logger [lib/streamlit/logger.py:82]()
```

Sources: [lib/streamlit/logger.py:60-84](), [lib/streamlit/logger.py:23]()

### Default Message Format

The system defines a standard log message format that includes a high-precision timestamp, level, name, and message:

```python
DEFAULT_LOG_MESSAGE: Final = "%(asctime)s %(levelname) -7s %(name)s: %(message)s"
```

The system also enforces a specific millisecond format `"%s.%03d"` to ensure sub-second precision in logs.

Sources: [lib/streamlit/logger.py:23](), [lib/streamlit/logger.py:79]()

## External System Integration

### Tornado Web Server Logging

Streamlit overrides Tornado's default logging behavior to ensure server logs match the application's formatting and level settings. The `init_tornado_logs()` function initializes the standard Tornado loggers.

| Tornado Logger | Purpose |
|----------------|---------|
| `tornado.access` | HTTP request/response logs |
| `tornado.application` | Errors in the application code |
| `tornado.general` | General low-level server events |

This function is safe to call even when the Server is not running because it does not import Tornado directly.

Sources: [lib/streamlit/logger.py:91-101]()

## Usage Patterns

### Logger Acquisition Pattern

Standard usage within any Streamlit module involves importing the `logger` utility and passing `__name__` to ensure the logger is named after the module file path.

```python
from streamlit import logger
LOG = logger.get_logger(__name__)

LOG.info("Initializing component...")
```

Sources: [lib/streamlit/__init__.py:61](), [lib/streamlit/delta_generator.py:39](), [lib/streamlit/runtime/app_session.py:29]()

### Configuration Updates

When the configuration system reloads or updates, it can trigger `update_formatter()`, which iterates through all registered loggers in the `_loggers` dictionary and reapplies the formatting logic defined in `setup_formatter()`.

Sources: [lib/streamlit/logger.py:86-89]()

## Testing and Validation

The logging system is validated via `lib/tests/streamlit/logger_test.py`. Key test cases include:

1.  **Level Setting**: Verifying that `set_log_level` correctly updates the underlying `logging` module levels [lib/tests/streamlit/logger_test.py:35-47]().
2.  **Error Handling**: Ensuring that invalid log levels cause a `SystemExit` with code 1 [lib/tests/streamlit/logger_test.py:48-53]().
3.  **Formatter Logic**: Using `unittest.mock.patch` to simulate different configuration states and verifying that the `StreamHandler` receives the correct format string [lib/tests/streamlit/logger_test.py:63-80]().
4.  **Tornado Integration**: Confirming that `init_tornado_logs` populates the `_loggers` registry with the expected Tornado-specific keys [lib/tests/streamlit/logger_test.py:81-86]().

Sources: [lib/tests/streamlit/logger_test.py:1-86]()

---

