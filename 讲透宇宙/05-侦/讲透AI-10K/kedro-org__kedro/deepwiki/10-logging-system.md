<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 10 Logging System · fetched 2026-11-19 -->

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/logging.py](kedro/logging.py)
- [kedro/utils.py](kedro/utils.py)
- [tests/framework/project/test_logging.py](tests/framework/project/test_logging.py)

</details>



## Purpose and Scope

Kedro's logging system provides enhanced logging capabilities built on Python's standard logging framework, with rich formatting, improved tracebacks, and project-level configuration management. The system is designed to provide better developer experience through colorized output, structured formatting, and integration with Kedro's project lifecycle.

This document covers the logging infrastructure, configuration management, and rich formatting features. For information about project configuration and settings, see [Configuration System](#6). For details about session and context management, see [Session and Context](#5).

## System Architecture

The logging system is built around a custom `RichHandler` that extends the standard Rich logging handler with Kedro-specific features. The system integrates with Kedro's project configuration and provides environment-aware logging setup.

```mermaid
graph TB
    subgraph "Configuration Layer"
        A[KEDRO_LOGGING_CONFIG] --> B["_ProjectLogging"]
        C["conf/logging.yml"] --> B
        D["Default Config"] --> B
    end
    
    subgraph "Handler Layer"
        B --> E["RichHandler"]
        E --> F["rich.logging.RichHandler"]
        E --> G["rich.traceback.install"]
        E --> H["rich.pretty.install"]
    end
    
    subgraph "Application Layer"
        I["Logger instances"] --> E
        J["DataCatalog"] --> I
        K["Pipeline execution"] --> I
        L["CLI commands"] --> I
    end
    
    subgraph "Output Layer"
        E --> M["Console output"]
        E --> N["File output"]
        E --> O["Structured logs"]
    end
    
    subgraph "Environment Detection"
        P["_is_databricks()"] --> E
        Q["Environment variables"] --> B
    end
```

Sources: [kedro/logging.py:16-82](), [tests/framework/project/test_logging.py:17-27](), [kedro/utils.py:102-111]()

## Core Components

### RichHandler Class

The `RichHandler` is the centerpiece of Kedro's logging system, extending Rich's logging handler with additional features:

```mermaid
graph LR
    subgraph "RichHandler Features"
        A["RichHandler.__init__"] --> B["Set markup=True default"]
        A --> C["logging.captureWarnings(True)"]
        A --> D["rich.pretty.install()"]
        A --> E["Traceback configuration"]
        
        F["RichHandler.emit"] --> G["Process rich_format extra"]
        F --> H["Apply color markup"]
        F --> I["Call super().emit()"]
    end
    
    subgraph "Rich Integration"
        J["rich.logging.RichHandler"] --> A
        K["rich.traceback.install"] --> E
        L["rich.pretty.install"] --> D
    end
    
    subgraph "Configuration Mapping"
        M["tracebacks_*"] --> E
        N["Constructor kwargs"] --> O["Traceback install kwargs"]
    end
```

The handler provides several key capabilities:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Rich Markup** | Colored text formatting with markup syntax | `markup: True` (default) |
| **Pretty Printing** | Enhanced object representation | Automatically enabled |
| **Rich Tracebacks** | Improved traceback formatting | `rich_tracebacks: True` |
| **Warning Capture** | Redirect warnings to logging | Always enabled |
| **Color Formatting** | Dynamic color application via `rich_format` | Runtime via log record extra |

Sources: [kedro/logging.py:16-82](), [tests/framework/project/test_logging.py:64-138]()

### Configuration System

The logging configuration follows a hierarchical approach with multiple sources:

```mermaid
graph TD
    subgraph "Configuration Sources"
        A["KEDRO_LOGGING_CONFIG env var"] --> B["Custom config file"]
        C["conf/logging.yml"] --> D["Project config"]
        E["Default configuration"] --> F["Built-in settings"]
    end
    
    subgraph "Loading Priority"
        B --> G["_ProjectLogging.data"]
        D --> G
        F --> G
    end
    
    subgraph "Configuration Structure"
        G --> H["version: 1"]
        G --> I["disable_existing_loggers: False"]
        G --> J["handlers.rich"]
        G --> K["loggers.kedro"]
        G --> L["loggers.<project_name>"]
        G --> M["root.handlers"]
    end
    
    subgraph "Handler Configuration"
        J --> N["class: kedro.logging.RichHandler"]
        J --> O["rich_tracebacks: True"]
        J --> P["tracebacks_show_locals: optional"]
        J --> Q["tracebacks_suppress: optional"]
    end
```

Sources: [tests/framework/project/test_logging.py:43-61](), [tests/framework/project/test_logging.py:175-192]()

## Rich Integration Features

### Markup and Formatting

The system supports Rich markup for colored and styled text output:

```mermaid
graph LR
    subgraph "Markup Processing"
        A["Log message with args"] --> B["Check for rich_format extra"]
        B --> C["Apply _format_rich() to args"]
        C --> D["Update LogRecord"]
        D --> E["Emit formatted message"]
    end
    
    subgraph "Format Types"
        F["String markup"] --> G["[red]text[/red]"]
        H["List of colors"] --> I["[blue]arg1[/blue], [red]arg2[/red]"]
    end
    
    subgraph "Validation"
        J["Type checking"] --> K["List required for rich_format"]
        K --> L["TypeError if invalid"]
    end
```

The `_format_rich` function provides the core markup functionality:

- Input: `value` (string) and `markup` (color/style)
- Output: `[markup]value[/markup]` format
- Used by: `RichHandler.emit()` and utility functions

Sources: [kedro/logging.py:62-82](), [kedro/utils.py:163-166](), [tests/framework/project/test_logging.py:154-158]()

### Traceback Enhancement

Rich traceback features provide improved error reporting with configurable options:

| Configuration Option | Purpose | Default |
|----------------------|---------|---------|
| `rich_tracebacks` | Enable/disable rich tracebacks | `True` |
| `tracebacks_show_locals` | Show local variables in tracebacks | Not set |
| `tracebacks_suppress` | Modules/paths to suppress from tracebacks | `[click, sys.executable.parent]` |

The system automatically suppresses Click framework and Python executable paths to reduce noise in tracebacks.

Sources: [kedro/logging.py:42-60](), [tests/framework/project/test_logging.py:90-138]()

## Environment-Specific Behavior

### Databricks Compatibility

The logging system includes special handling for Databricks environments:

```mermaid
graph TD
    subgraph "Environment Detection"
        A["_is_databricks()"] --> B["Check DATABRICKS_RUNTIME_VERSION"]
        B --> C["Return True/False"]
    end
    
    subgraph "Rich Handler Behavior"
        C --> D["If Databricks"]
        C --> E["If not Databricks"]
        D --> F["Skip rich.traceback.install()"]
        D --> G["Enable rich.pretty.install()"]
        E --> H["Enable rich.traceback.install()"]
        E --> I["Enable rich.pretty.install()"]
    end
    
    subgraph "Reason"
        J["Rich traceback incompatibility"] --> F
        K["GitHub issue #2455"] --> J
    end
```

Sources: [kedro/logging.py:56-60](), [kedro/utils.py:102-111](), [tests/framework/project/test_logging.py:141-152]()

### Project Integration

The logging system integrates with Kedro's project configuration:

```mermaid
graph TB
    subgraph "Project Setup"
        A["configure_project(project_name)"] --> B["Update LOGGING.data"]
        B --> C["Add project logger config"]
        C --> D["Set project logger level"]
    end
    
    subgraph "Logger Hierarchy"
        E["root logger"] --> F["kedro logger"]
        E --> G["<project_name> logger"]
        F --> H["INFO level"]
        G --> I["INFO level"]
    end
    
    subgraph "Handler Assignment"
        J["RichHandler"] --> E
        K["Console output"] --> J
        L["Rich formatting"] --> J
    end
```

Sources: [tests/framework/project/test_logging.py:36-41]()

## DataCatalog Integration

The logging system provides special integration with the DataCatalog for dataset operations:

```mermaid
graph LR
    subgraph "DataCatalog Logging"
        A["DataCatalog._use_rich_markup"] --> B["Control markup usage"]
        B --> C["If True: Use rich markup"]
        B --> D["If False: Plain text"]
    end
    
    subgraph "Rich Handler Detection"
        E["_has_rich_handler()"] --> F["Check logger handlers"]
        F --> G["Look for RichHandler instances"]
        G --> H["Return boolean result"]
    end
    
    subgraph "Conditional Formatting"
        I["Dataset operations"] --> J["Check _use_rich_markup"]
        J --> K["Apply appropriate formatting"]
        K --> L["Log with/without markup"]
    end
```

The system includes utility functions to detect Rich handler presence and format messages appropriately based on the handler type.

Sources: [kedro/utils.py:152-161](), [tests/framework/project/test_logging.py:194-219]()

## Configuration Examples

### Default Configuration Structure

```yaml
version: 1
disable_existing_loggers: False
handlers:
  rich:
    class: "kedro.logging.RichHandler"
    rich_tracebacks: True
loggers:
  kedro:
    level: "INFO"
root:
  handlers: ["rich"]
```

### Extended Configuration with Traceback Options

```yaml
version: 1
disable_existing_loggers: False
handlers:
  rich:
    class: "kedro.logging.RichHandler"
    rich_tracebacks: True
    tracebacks_show_locals: True
    tracebacks_suppress: ["custom_module"]
loggers:
  kedro:
    level: "DEBUG"
  my_project:
    level: "INFO"
root:
  handlers: ["rich"]
```

Sources: [tests/framework/project/test_logging.py:17-27](), [tests/framework/project/test_logging.py:99-112]()

---

