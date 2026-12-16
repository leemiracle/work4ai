<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 2 Core Infrastructure · fetched 2026-11-12 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/core/__init__.py](sequoia_x/core/__init__.py)
- [sequoia_x/core/config.py](sequoia_x/core/config.py)
- [sequoia_x/core/logger.py](sequoia_x/core/logger.py)

</details>



The `sequoia_x/core/` package provides the foundational utilities required by all other layers of the Sequoia-X system. It handles system-wide configuration via environment variables and provides a standardized, rich-text logging interface used for monitoring the execution of data synchronization and strategy execution.

### Infrastructure Components Relationship

The following diagram illustrates how the core infrastructure entities interact with the rest of the system during initialization and runtime.

**System Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Configuration"]
        B["Runtime Monitoring"]
    end

    subgraph "Code Entity Space"
        direction TB
        C["Settings Class"]
        D["get_settings() Singleton"]
        E["get_logger() Factory"]
        F["RichHandler"]
    end

    A -->|"loads .env/ENV"| C
    C -.->|"instantiated by"| D
    B -->|"visualized via"| F
    F -.->|"configured in"| E

    D -- "Injected into" --> G["DataEngine"]
    D -- "Injected into" --> H["Strategy Loop"]
    E -- "Provides loggers for" --> I["All Modules"]
```
**Sources:** [sequoia_x/core/config.py:6-17](), [sequoia_x/core/logger.py:9-39]()

---

## 2.1 Configuration Management (Settings)

The system utilizes `pydantic-settings` to manage configuration in a type-safe manner. The primary entity is the `Settings` class, which automatically maps environment variables and `.env` files to Python attributes.

### Key Responsibilities
- **Type Validation**: Ensures that critical paths like `db_path` and URLs are present and correctly typed.
- **Dynamic Webhook Routing**: Implements a prefix-scanning mechanism where any environment variable starting with `STRATEGY_WEBHOOK_` is automatically parsed into a dictionary. This allows different strategies to route their results to specific Feishu bots without hardcoding values in the source code.
- **Singleton Access**: The `get_settings()` function ensures a single configuration instance is shared across the application lifecycle.

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `db_path` | `str` | `"data/sequoia_v2.db"` | Path to the SQLite database file. |
| `start_date` | `str` | `"2024-01-01"` | Default start date for historical data backfills. |
| `feishu_webhook_url` | `str` | *Required* | The default Feishu bot URL for notifications. |
| `strategy_webhooks` | `dict` | `{}` | Map of strategy keys to specific bot URLs. |

For a deep dive into the prefix scanning mechanism and routing logic, see **[Configuration Management (Settings)](#2.1)**.

**Sources:** [sequoia_x/core/config.py:6-10](), [sequoia_x/core/config.py:59-71](), [sequoia_x/core/config.py:77-92]()

---

## 2.2 Logging (get_logger)

Sequoia-X uses a centralized logging factory to provide structured and visually distinct console output. This is critical for debugging complex data synchronization tasks and identifying strategy triggers in real-time.

### Implementation Details
- **Rich Integration**: Uses `RichHandler` to provide color-coded logs, formatted timestamps, and readable tracebacks for exceptions.
- **Idempotency**: The `get_logger()` factory checks if a logger already has handlers registered before adding new ones, preventing duplicate log entries when modules are imported multiple times.
- **Standardized Levels**: Configured to `DEBUG` by default, allowing granular visibility into the `DataEngine` operations and strategy filtering logic.

**Logging Architecture**
```mermaid
graph LR
    subgraph "Logging Pipeline"
        direction LR
        L["get_logger(name)"] -->|"Check handlers"| I{"Exists?"}
        I -->|"Yes"| R["Return Logger"]
        I -->|"No"| C["Create RichHandler"]
        C --> S["Set Formatter: '%(name)s - %(message)s'"]
        S --> R
    end
```

For details on log levels and handler configuration, see **[Logging (get_logger)](#2.2)**.

**Sources:** [sequoia_x/core/logger.py:9-15](), [sequoia_x/core/logger.py:23-39]()

---

