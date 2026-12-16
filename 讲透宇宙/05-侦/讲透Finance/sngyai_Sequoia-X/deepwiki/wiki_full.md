# Page: Sequoia-X V2 Overview

# Sequoia-X V2 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



Sequoia-X V2 is a quantitative stock selection system designed for the A-share market, rebuilt with modern Python engineering standards. It focuses on Object-Oriented Programming (OOP) architecture, vectorized computation, and incremental data updates to provide a reliable daily screening pipeline.

The system automates the process of fetching market data from [baostock](http://baostock.com), storing it in a local SQLite database, executing a suite of technical analysis strategies, and notifying users via Feishu (Lark) interactive cards [README.md:9-13]().

### System Architecture Overview

The system is structured into four primary layers that handle the lifecycle of a quantitative scan:

1.  **Configuration & Infrastructure**: Managed by `Pydantic` for environment validation and `Rich` for structured logging [sequoia_x/core/config.py:10-18](), [sequoia_x/core/logger.py:11-20]().
2.  **Data Layer**: A `DataEngine` that abstracts SQLite interactions and manages data synchronization from Baostock using multiprocessing [sequoia_x/data/engine.py:24-35]().
3.  **Strategy Layer**: An extensible framework where concrete strategies (e.g., `TurtleTradeStrategy`, `RpsBreakoutStrategy`) implement a standard `run()` interface [sequoia_x/strategy/base.py:11-20]().
4.  **Notification Layer**: A `FeishuNotifier` that formats strategy results into rich Markdown cards and routes them to specific webhooks based on strategy type [sequoia_x/notify/feishu.py:15-25]().

### Logic Flow: Natural Language to Code Entities

The following diagram illustrates how high-level system requirements translate into specific code components and their interactions during a standard execution cycle.

**System Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Environment"]
        B["Sync Market Data"]
        C["Run Quantitative Screens"]
        D["Send Alerts"]
    end

    subgraph "Code Entity Space"
        A1["get_settings()"]
        B1["DataEngine.sync_today_bulk()"]
        C1["BaseStrategy.run()"]
        D1["FeishuNotifier.send()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.->|"provides Settings to"| B1
    B1 -.->|"populates"| DB[("sequoia_v2.db")]
    DB -.->|"queried by"| C1
    C1 -.->|"returns symbols to"| D1
```
Sources: [main.py:41-89](), [sequoia_x/core/config.py:72-78](), [sequoia_x/data/engine.py:161-165](), [sequoia_x/strategy/base.py:28-36]()

### Execution Modes

The system operates in two distinct modes via `main.py` to balance speed and data integrity:

*   **Daily Mode**: The default mode optimized for speed. It uses 8-process parallel fetching via `sync_today_bulk()` to update the local database with the latest day's data, executes strategies, and sends notifications. This typically completes in 2–3 minutes [main.py:59-62](), [README.md:19-20]().
*   **Backfill Mode**: Triggered by the `--backfill` flag. It performs a comprehensive historical data pull for all ~5200 A-share stocks. This mode is sequential and idempotent, ensuring a complete local history (Post-Adjusted/hfq) for vectorized strategy calculations [main.py:51-57](), [README.md:21-22]().

**Operational Flow**
```mermaid
graph LR
    subgraph "Entrypoint: main.py"
        START["Start"] --> PARSE{"argparse: --backfill?"}
        
        subgraph "Backfill Mode"
            PARSE -- "Yes" --> BF["DataEngine.backfill()"]
            BF --> END["Exit"]
        end
        
        subgraph "Daily Mode"
            PARSE -- "No" --> SYNC["DataEngine.sync_today_bulk()"]
            SYNC --> STRAT["Strategy Loop"]
            STRAT --> NOTIFY["FeishuNotifier.send()"]
            NOTIFY --> END
        end
    end

    subgraph "Data Storage"
        BF --> SQL[("stock_daily table")]
        SYNC --> SQL
    end
```
Sources: [main.py:31-57](), [sequoia_x/data/engine.py:118-125](), [README.md:113-118]()

### Getting Started
To set up the environment, install dependencies using `uv` or `pip`, and configure your `.env` file with the required Feishu webhooks. 
For details, see [Getting Started (#1.1)]().

### Detailed Architecture
The system follows a strict dependency flow from core infrastructure up to the orchestration layer in `main.py`.
For details, see [System Architecture (#1.2)]().

### Core Strategies
Sequoia-X V2 includes six built-in strategies ranging from trend-following (Turtle Trade, RPS) to pattern recognition (High Tight Flag, Limit Up Shakeout).
For details, see [Strategy Framework (#4)]().

Sources: [README.md:26-35](), [main.py:64-72](), [sequoia_x/strategy/base.py:11-20]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides a step-by-step walkthrough for setting up the Sequoia-X V2 environment, configuring the necessary parameters, and executing the system in its two primary operational modes. Sequoia-X is designed for technical users who require a robust, local quantitative stock selection pipeline for the A-share market.

## Prerequisites

Before installation, ensure your environment meets the following requirements:

*   **Python Version**: `>= 3.10` [pyproject.toml:4-4]().
*   **Network Access**: Ability to connect to `baostock.com` for market data [README.md:12-13]() and `open.feishu.cn` for notifications [README.md:59-60]().
*   **Disk Space**: Sufficient space for the SQLite database (approximately 12 minutes of data backfilling for ~5200 stocks) [README.md:65-68]().

## Installation

The project uses modern Python packaging standards. While `pip` is supported, the use of `uv` is recommended for faster dependency resolution and virtual environment management [README.md:48-53]().

### Using uv (Recommended)
```bash
# Sync dependencies and create virtual environment
uv sync
```

### Using pip
```bash
# Install the package and its dependencies in editable mode
pip install .
```

The system depends on several key libraries, including `baostock` for data, `pydantic-settings` for configuration, and `rich` for structured logging [pyproject.toml:5-12]().

## Environment Configuration

Sequoia-X utilizes a `.env` file to manage sensitive information and system paths. This configuration is handled by the `Settings` class in `sequoia_x/core/config.py` [README.md:94-94]().

1.  **Create the environment file**:
    ```bash
    cp .env.example .env
    ```
2.  **Configure key variables**:
    Open `.env` and modify the following fields as needed [.env.example:1-17]():
    *   `DB_PATH`: The location of the SQLite database (default: `data/sequoia_v2.db`).
    *   `START_DATE`: The earliest date for historical data backfilling.
    *   `FEISHU_WEBHOOK_URL`: Your primary Feishu bot webhook.
    *   `STRATEGY_WEBHOOK_<KEY>`: Optional strategy-specific webhooks for routing different strategy results to different bots.

### Configuration Flow Diagram

The following diagram illustrates how the `Settings` class loads and distributes configuration data across the system.

"Configuration to Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ENV[".env File"]
        CLI["Command Line Arguments"]
    end

    subgraph "Code Entity Space"
        S["Settings (pydantic_settings.BaseSettings)"]
        GE["get_settings() singleton"]
        MN["main.py Entrypoint"]
    end

    ENV -->|Loaded by| S
    CLI -->|Parsed by| MN
    S -->|Injected into| GE
    GE -->|Used by| DE["DataEngine (engine.py)"]
    GE -->|Used by| BS["BaseStrategy (base.py)"]
    GE -->|Used by| FN["FeishuNotifier (feishu.py)"]
```
Sources: [sequoia_x/core/config.py:10-44](), [main.py:1-20](), [README.md:90-95]()

## Operational Modes

Sequoia-X operates in two distinct modes controlled by the `--backfill` flag in `main.py` [main.py:22-30]().

### 1. Backfill Mode (Initial Setup)
This mode is required during the first run to populate the local SQLite database with historical daily K-line data (adjusted using "hfq" - back-adjustment) [README.md:113-118]().

*   **Command**: `python main.py --backfill` [README.md:21-21]()
*   **Execution**: Iterates through all A-share symbols and fetches historical data from the `START_DATE` defined in configuration [README.md:65-68]().
*   **Duration**: Approximately 12 minutes for the entire market [README.md:68-68]().

### 2. Daily Mode (Incremental Update)
This is the standard operational mode for daily use after the market closes.

*   **Command**: `python main.py` [README.md:20-20]()
*   **Execution Flow**:
    1.  **Incremental Sync**: Uses 8 parallel processes to fetch only the missing data since the last update [README.md:118-118]().
    2.  **Strategy Execution**: Runs all registered strategies (e.g., `TurtleTradeStrategy`, `RpsBreakoutStrategy`) against the updated dataset [README.md:98-105]().
    3.  **Notification**: Aggregates results and sends them via `FeishuNotifier` [README.md:106-107]().

### System Execution Logic

This diagram maps the high-level operational modes to the specific functions and classes responsible for the data flow.

"Execution Mode to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Daily Mode (python main.py)"
        SYNC["DataEngine.sync_today_bulk()"]
        STRAT["Strategy.run() loop"]
        NOTIFY["FeishuNotifier.send()"]
    end

    subgraph "Backfill Mode (python main.py --backfill)"
        BFILL["DataEngine.backfill()"]
    end

    subgraph "Shared Infrastructure"
        BS["baostock (Data Provider)"]
        SQL["SQLite (data/sequoia_v2.db)"]
    end

    BFILL -->|Fetch All| BS
    BFILL -->|Write| SQL
    
    SYNC -->|Fetch Delta| BS
    SYNC -->|Write| SQL
    SQL -->|Read OHLCV| STRAT
    STRAT -->|Results| NOTIFY
```
Sources: [main.py:22-55](), [sequoia_x/data/engine.py:10-50](), [README.md:17-22]()

## Scheduling with Crontab

To automate the system, it is recommended to schedule the daily mode after the A-share market data is fully settled (typically after 19:00 CST) [README.md:76-80]().

```cron
# Example: Run every weekday at 19:15
15 19 * * 1-5 cd /path/to/Sequoia-X && .venv/bin/python main.py >> log.txt 2>&1
```

Sources: [README.md:79-80]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [sequoia_x/__init__.py](sequoia_x/__init__.py)

</details>



The Sequoia-X V2 system is built on a modular, four-layer architecture designed for reliability, scalability, and ease of extension. It transitions from raw data acquisition via external APIs to actionable investment signals delivered through enterprise messaging platforms.

## Architectural Layers

The system is organized into four distinct layers that handle configuration, data persistence, business logic (strategies), and communication.

1.  **Configuration Layer**: Manages environment variables and application settings using Pydantic for validation.
2.  **Data Layer**: Orchestrates data fetching from the Baostock API and manages a local SQLite state to ensure high-performance vector calculations.
3.  **Strategy Layer**: An extensible framework where individual stock selection algorithms process historical data to identify trading opportunities.
4.  **Notification Layer**: Formats strategy outputs into interactive visual cards and routes them to specific Feishu (Lark) webhooks.

### Layered Architecture Overview

The following diagram illustrates the relationship between these layers and the specific code entities that define them.

**Diagram: Sequoia-X Layered Architecture**
```mermaid
graph TD
    subgraph "Configuration Layer"
        Settings["Settings (sequoia_x/core/config.py)"]
    end

    subgraph "Data Layer"
        DataEngine["DataEngine (sequoia_x/data/engine.py)"]
        SQLite["SQLite (sequoia_v2.db)"]
        Baostock["Baostock API"]
    end

    subgraph "Strategy Layer"
        BaseStrategy["BaseStrategy (sequoia_x/strategy/base.py)"]
        ConcreteStrategies["Strategy Suite (e.g., TurtleTradeStrategy)"]
    end

    subgraph "Notification Layer"
        FeishuNotifier["FeishuNotifier (sequoia_x/notify/feishu.py)"]
    end

    Settings --> DataEngine
    Settings --> FeishuNotifier
    Baostock <--> DataEngine
    DataEngine <--> SQLite
    DataEngine --> BaseStrategy
    BaseStrategy --> ConcreteStrategies
    ConcreteStrategies --> FeishuNotifier
```
Sources: [sequoia_x/core/config.py:10-40](), [sequoia_x/data/engine.py:15-30](), [sequoia_x/strategy/base.py:10-25](), [sequoia_x/notify/feishu.py:12-25]()

---

## Execution Modes

The system operates in two primary modes, controlled via CLI arguments in the main entrypoint [main.py:31-38]().

### 1. Backfill Mode (`--backfill`)
Used for initial setup or recovering large gaps in history.
*   **Workflow**: Fetches all symbols from Baostock → Iterates through symbols → Downloads full historical daily K-lines (Adjusted) → Persists to SQLite.
*   **Performance**: Takes approximately 12 minutes for ~5200 symbols [README.md:68-68]().

### 2. Daily Mode (Default)
The standard operational mode for daily stock selection.
*   **Workflow**: `sync_today_bulk()` (8-process parallel sync) → Strategy Execution → Feishu Notification.
*   **Performance**: Completes in 2–3 minutes [README.md:20-20]().

**Diagram: Execution Flow in main.py**
```mermaid
sequenceDiagram
    participant M as main.py
    participant S as Settings
    participant DE as DataEngine
    participant STR as Strategies
    participant N as FeishuNotifier

    M->>S: get_settings()
    M->>DE: DataEngine(settings)
    
    alt Backfill Mode
        M->>DE: get_all_symbols()
        M->>DE: backfill(symbols)
    else Daily Mode
        M->>DE: sync_today_bulk()
        loop For each Strategy in strategies
            M->>STR: strategy.run()
            STR->>DE: get_ohlcv(symbol)
            DE-->>STR: DataFrame
            M->>N: send(selected_symbols)
        end
    end
```
Sources: [main.py:41-92](), [README.md:17-22]()

---

## Data Flow and Persistence

The `DataEngine` acts as the central hub for data movement. It ensures that strategies always have access to "Post-Adjusted" (hfq) price data to maintain the integrity of technical indicators [README.md:115-117]().

### Data Acquisition Pipeline
1.  **Baostock Integration**: The system uses `baostock` for free, registration-less data access [README.md:12-13]().
2.  **Concurrency**: In daily mode, the system utilizes a `multiprocessing.Pool` (8 processes) within `sync_today_bulk()` to fetch data in parallel, significantly reducing I/O wait times [README.md:118-118]().
3.  **Local Storage**: Data is stored in a SQLite table named `stock_daily`. A unique index on `(code, date)` prevents duplicate entries during incremental updates [sequoia_x/data/engine.py:53-56]().

**Diagram: Data Engine Internal Logic**
```mermaid
graph LR
    subgraph "External"
        BS["Baostock API"]
    end

    subgraph "sequoia_x/data/engine.py"
        DE["DataEngine Class"]
        Worker["_bs_fetch_batch (Process Worker)"]
    end

    subgraph "Local Storage"
        DB[("sequoia_v2.db")]
    end

    DE -- "Spawn 8x" --> Worker
    Worker -- "query_history_k_data_plus" --> BS
    Worker -- "INSERT OR IGNORE" --> DB
    DE -- "get_ohlcv()" --> DB
```
Sources: [sequoia_x/data/engine.py:100-140](), [sequoia_x/data/engine.py:165-190]()

---

## Strategy and Notification Dispatch

The strategy framework uses a dependency injection pattern. Each strategy receives the `DataEngine` and `Settings` instances during initialization [main.py:65-72]().

### Webhook Routing
Strategies are decoupled from notification logic via a `webhook_key` [sequoia_x/strategy/base.py:18-18]().
1.  A strategy (e.g., `TurtleTradeStrategy`) defines its `webhook_key`.
2.  `main.py` collects the list of selected symbols from `strategy.run()`.
3.  `FeishuNotifier` uses `settings.get_webhook_url(webhook_key)` to determine which specific Feishu bot should receive the results [main.py:85-89]().

This allows different strategies to alert different Feishu groups based on environment variables (e.g., `STRATEGY_WEBHOOK_TURTLE`).

Sources: [sequoia_x/strategy/base.py:10-25](), [sequoia_x/core/config.py:45-55](), [main.py:77-92]()

---

# Page: Core Infrastructure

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

# Page: Configuration Management (Settings)

# Configuration Management (Settings)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [pyproject.toml](pyproject.toml)
- [sequoia_x/core/config.py](sequoia_x/core/config.py)

</details>



The Sequoia-X configuration system provides a centralized, type-safe mechanism for managing application environment variables and `.env` files. Built upon `pydantic-settings`, it ensures that critical parameters—such as database paths and notification endpoints—are validated at runtime before the system begins execution.

### The Settings Class

The core of the configuration layer is the `Settings` class [sequoia_x/core/config.py:6-71](). It inherits from `BaseSettings` to leverage automatic environment variable mapping and validation.

#### Required and Optional Fields
The system distinguishes between default-valued parameters and mandatory configuration:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `db_path` | `str` | `"data/sequoia_v2.db"` | Filepath for the SQLite database [sequoia_x/core/config.py:7](). |
| `start_date` | `str` | `"2024-01-01"` | The earliest date for historical data backfilling [sequoia_x/core/config.py:8](). |
| `feishu_webhook_url` | `str` | *Required* | The primary Feishu bot endpoint used as a fallback [sequoia_x/core/config.py:9](). |
| `strategy_webhooks` | `dict` | `{}` | A mapping of strategy keys to specific bot URLs [sequoia_x/core/config.py:10](). |

**Sources:** [sequoia_x/core/config.py:6-10](), [.env.example:1-17]()

---

### Prefix Scanning Mechanism

Sequoia-X implements a dynamic scanning mechanism to allow per-strategy notification routing without pre-defining every possible strategy in the code. This is achieved by filtering environment variables with the `STRATEGY_WEBHOOK_` prefix.

#### Implementation Detail
The `model_post_init` method [sequoia_x/core/config.py:45-57]() intercepts the initialization process. It iterates through `os.environ` to find keys starting with `STRATEGY_WEBHOOK_`. These keys are transformed (prefix removed, converted to lowercase) and injected into the `strategy_webhooks` dictionary.

**Data Flow: Environment to Settings Entity**
The following diagram illustrates how raw environment variables are transformed into the structured `Settings` object.

```mermaid
graph TD
    subgraph "Natural Language Space (.env / Shell)"
        ENV_FALLBACK["FEISHU_WEBHOOK_URL"]
        ENV_MA["STRATEGY_WEBHOOK_MA_VOLUME"]
        ENV_TURTLE["STRATEGY_WEBHOOK_TURTLE"]
    end

    subgraph "Code Entity Space (sequoia_x/core/config.py)"
        S_CLASS["class Settings(BaseSettings)"]
        S_POST["model_post_init()"]
        S_DICT["Settings.strategy_webhooks (dict)"]
    end

    ENV_FALLBACK -->|"Direct Mapping"| S_CLASS
    ENV_MA -->|"Prefix Scan"| S_POST
    ENV_TURTLE -->|"Prefix Scan"| S_POST
    S_POST -->|"Parsed: {'ma_volume': '...', 'turtle': '...'}"| S_DICT
```
**Sources:** [sequoia_x/core/config.py:45-57](), [sequoia_x/core/config.py:19-43]()

---

### Webhook Routing Logic

The `get_webhook_url()` method [sequoia_x/core/config.py:59-71]() acts as the routing engine for the notification layer. It allows different strategies to send alerts to different Feishu groups.

1.  **Lookup**: The method receives a `webhook_key` (e.g., `"ma_volume"`).
2.  **Match**: It checks if this key exists in the `strategy_webhooks` dictionary [sequoia_x/core/config.py:71]().
3.  **Fallback**: If the key is missing, it returns the global `feishu_webhook_url` [sequoia_x/core/config.py:71]().

**Logic Flow: Webhook Resolution**
```mermaid
flowchart TD
    START["Call get_webhook_url(webhook_key)"]
    CHECK_MAP{"Is key in strategy_webhooks?"}
    RET_SPECIFIC["Return specific URL"]
    RET_FALLBACK["Return feishu_webhook_url"]

    START --> CHECK_MAP
    CHECK_MAP -- "Yes" --> RET_SPECIFIC
    CHECK_MAP -- "No" --> RET_FALLBACK
```
**Sources:** [sequoia_x/core/config.py:59-71]()

---

### Singleton Factory

To prevent redundant file I/O and environment parsing, Sequoia-X uses a singleton pattern via the `get_settings()` function [sequoia_x/core/config.py:77-92]().

*   **Lazy Loading**: The `Settings` object is only instantiated when `get_settings()` is first called [sequoia_x/core/config.py:90-91]().
*   **Validation**: If required fields like `feishu_webhook_url` are missing in the `.env` or environment, Pydantic will raise a `ValidationError` during this first call [sequoia_x/core/config.py:87]().
*   **Global Access**: The private `_settings` variable [sequoia_x/core/config.py:74]() caches the instance for subsequent calls.

**Interaction: Singleton Access**
```mermaid
sequenceDiagram
    participant M as main.py
    participant G as get_settings()
    participant S as Settings Class
    participant E as .env File

    M->>G: Request Settings
    alt _settings is None
        G->>S: Instantiate Settings()
        S->>E: Load & Validate Vars
        S-->>G: Instance Created
        G-->>M: Return Instance
    else _settings exists
        G-->>M: Return Cached Instance
    end
```
**Sources:** [sequoia_x/core/config.py:74-92]()

---

# Page: Logging (get_logger)

# Logging (get_logger)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sequoia_x/core/logger.py](sequoia_x/core/logger.py)

</details>



The Sequoia-X logging infrastructure is designed to provide high-readability, colorized, and structured terminal output across all system components. It leverages the `rich` library to enhance standard Python logging with features like automatic traceback formatting and timestamping.

## Logging Architecture

The system uses a centralized factory pattern to manage logger instantiation. This ensures that every module in the codebase follows a consistent output format while maintaining isolation between different component logs.

### Natural Language to Code Entity Mapping: Logging Flow

The following diagram illustrates how a module obtains a logger and how the `get_logger` factory configures the underlying `logging` and `rich` components.

**Diagram: Logger Initialization and Configuration Flow**
```mermaid
graph TD
    subgraph "Module Space"
        A["Any Module (e.g., main.py)"] -- "calls with __name__" --> B["get_logger()"]
    end

    subgraph "sequoia_x/core/logger.py"
        B -- "checks" --> C{"logger.handlers?"}
        C -- "Exists (Idempotent)" --> D["Return Existing Logger"]
        C -- "Empty" --> E["Create RichHandler"]
        E -- "Set Format" --> F["logging.Formatter(_FORMAT)"]
        F -- "Set Level" --> G["logger.setLevel(logging.DEBUG)"]
        G -- "Disable Bubble-up" --> H["logger.propagate = False"]
        H --> I["Return New Logger"]
    end

    subgraph "External Libraries"
        E -- "Configures" --> J["rich.logging.RichHandler"]
        J -- "Uses" --> K["rich.console.Console"]
    end
```
**Sources:** [sequoia_x/core/logger.py:9-39]()

## The get_logger Factory Function

The `get_logger(name: str)` function is the primary entry point for logging within the application [sequoia_x/core/logger.py:9-22](). It encapsulates the complexity of setting up a `RichHandler` and ensures that logs are not duplicated if the function is called multiple times for the same module name.

### Key Configuration Attributes

The logger is configured with specific settings to balance detail and readability:

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Formatting** | `_FORMAT = "%(name)s - %(message)s"` | Simplifies the message to focus on the module origin and content [sequoia_x/core/logger.py:6](). |
| **Handler** | `RichHandler` | Provides color-coded levels and formatted tracebacks [sequoia_x/core/logger.py:28-32](). |
| **Time Format** | `[%Y-%m-%d %H:%M:%S]` | Standardized timestamping for all log entries [sequoia_x/core/logger.py:31](). |
| **Level** | `logging.DEBUG` | The logger is set to the most granular level by default [sequoia_x/core/logger.py:36](). |
| **Propagation** | `False` | Prevents logs from being passed to the root logger, avoiding duplicate terminal output [sequoia_x/core/logger.py:37](). |

### Idempotency and Handler Registration

To prevent the common issue of duplicate log entries in Python (caused by adding multiple handlers to the same logger instance), `get_logger` performs an idempotency check:

1. It retrieves the logger instance via `logging.getLogger(name)` [sequoia_x/core/logger.py:23]().
2. It inspects the `logger.handlers` list [sequoia_x/core/logger.py:25]().
3. If handlers already exist, it returns the instance immediately without further modification [sequoia_x/core/logger.py:26]().

**Sources:** [sequoia_x/core/logger.py:23-39]()

## Code Entity Association

The logging system bridges the gap between raw Python `logging` and the visual enhancements provided by `rich`.

**Diagram: Entity Relationship**
```mermaid
classDiagram
    class "logging.Logger" {
        +name: str
        +handlers: list
        +propagate: bool
        +addHandler(handler)
        +setLevel(level)
    }

    class "sequoia_x.core.logger" {
        +get_logger(name: str) Logger
        -_FORMAT: str
    }

    class "rich.logging.RichHandler" {
        +rich_tracebacks: bool
        +show_path: bool
        +log_time_format: str
    }

    "sequoia_x.core.logger" ..> "logging.Logger" : "Configures"
    "logging.Logger" *-- "rich.logging.RichHandler" : "Contains"
```
**Sources:** [sequoia_x/core/logger.py:1-39](), [pyproject.toml:9]()

## Usage Across the Codebase

Modules obtain a logger by passing their `__name__` to the factory. This results in log messages that are prefixed with the specific module path (e.g., `sequoia_x.data.engine`).

### Example Pattern
Standard usage involves a module-level logger instantiation:

```python
from sequoia_x.core.logger import get_logger

logger = get_logger(__name__)

def some_function():
    logger.info("Operation started")
    try:
        # logic
        pass
    except Exception:
        logger.exception("Operation failed")
```

### Dependencies
The logging module requires the `rich` library, which is defined as a core dependency in the project configuration [pyproject.toml:9]().

**Sources:** [sequoia_x/core/logger.py:1-40](), [pyproject.toml:1-12]()

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/data/__init__.py](sequoia_x/data/__init__.py)
- [sequoia_x/data/engine.py](sequoia_x/data/engine.py)

</details>



The Data Layer is responsible for the acquisition, persistence, and retrieval of historical and daily market data for the Chinese A-share market. It abstracts the complexities of the `baostock` API and provides a clean interface for strategies to consume OHLCV (Open, High, Low, Close, Volume) data via a local SQLite database.

## Overview

The data layer is encapsulated in the `sequoia_x/data/` package [sequoia_x/data/__init__.py:1-1](). The primary entry point is the `DataEngine` class, which manages the lifecycle of the local database and handles synchronization logic.

### Data Flow Architecture

The following diagram illustrates how data flows from the external provider into the local storage and finally to the strategy execution logic.

**Diagram: Data Ingestion and Retrieval Flow**
```mermaid
graph TD
    subgraph "External Provider"
        BS["baostock API"]
    end

    subgraph "Data Layer (sequoia_x/data/engine.py)"
        DE["DataEngine Class"]
        SQL[("SQLite: stock_daily")]
    end

    subgraph "Strategy Layer"
        STRAT["BaseStrategy Subclasses"]
    end

    BS -- "query_history_k_data_plus()" --> DE
    DE -- "to_sql() / execute()" --> SQL
    SQL -- "read_sql() / get_ohlcv()" --> DE
    DE -- "pd.DataFrame" --> STRAT
```
**Sources:** [sequoia_x/data/engine.py:56-62](), [sequoia_x/data/engine.py:80-87](), [sequoia_x/data/engine.py:188-195]()

## Key Components

### DataEngine
The `DataEngine` is the central orchestrator for data operations. Upon initialization, it ensures the SQLite database and necessary indices exist [sequoia_x/data/engine.py:64-70](). It handles:
*   **Symbol Mapping:** Converts numeric stock codes (e.g., "600000") to Baostock-specific formats (e.g., "sh.600000") [sequoia_x/data/engine.py:89-93]().
*   **Data Retrieval:** Provides `get_ohlcv()` to return historical price data as a `pandas.DataFrame` for strategy analysis [sequoia_x/data/engine.py:80-87]().
*   **State Management:** Tracks the latest available data per symbol using `MAX(date)` to prevent redundant API calls [sequoia_x/data/engine.py:72-78]().

### Local Storage (SQLite)
Data is stored in a single table named `stock_daily`. The schema is designed for efficient time-series lookups by enforcing a unique constraint on the combination of `symbol` and `date` [sequoia_x/data/engine.py:14-27]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `symbol` | TEXT | Stock ticker (numeric) |
| `date` | TEXT | ISO format date (YYYY-MM-DD) |
| `open/high/low/close` | REAL | Post-adjusted (后复权) prices |
| `volume` | REAL | Trading volume |
| `turnover` | REAL | Trading amount/turnover |

**Sources:** [sequoia_x/data/engine.py:14-31]()

## Synchronization Workflows

The system supports two primary methods for keeping the local database up to date:

1.  **Backfill (`backfill`)**: A sequential process used to populate historical data for a list of symbols from a defined `start_date`. It is typically run once during initial setup [sequoia_x/data/engine.py:158-185]().
2.  **Bulk Sync (`sync_today_bulk`)**: A high-performance, parallelized process that uses `multiprocessing.Pool` to fetch the latest daily bars for all symbols currently in the database [sequoia_x/data/engine.py:97-132]().

**Diagram: DataEngine Entity Mapping**
```mermaid
classDiagram
    class DataEngine {
        +db_path: str
        +start_date: str
        +_init_db()
        +get_ohlcv(symbol) pd.DataFrame
        +sync_today_bulk() int
        +backfill(symbols)
    }
    class SQLite_Internal {
        <<Database>>
        table stock_daily
        index idx_symbol_date
    }
    class Baostock_Worker {
        <<Function>>
        _bs_fetch_batch(tasks)
    }

    DataEngine --> SQLite_Internal : "manages"
    DataEngine ..> Baostock_Worker : "spawns via multiprocessing.Pool"
```
**Sources:** [sequoia_x/data/engine.py:34-53](), [sequoia_x/data/engine.py:56-70](), [sequoia_x/data/engine.py:100-132]()

## Detailed Sub-Pages

For deeper technical implementation details, refer to the following child pages:

*   **[DataEngine Internals](#3.1)**: Details on database initialization, the `stock_daily` schema, and internal helper methods for symbol formatting and local data retrieval.
*   **[Data Synchronization: Backfill and Incremental Update](#3.2)**: Comprehensive explanation of the `backfill()` and `sync_today_bulk()` workflows, including the use of multiprocessing and data cleaning logic.

---

# Page: DataEngine Internals

# DataEngine Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/data/__init__.py](sequoia_x/data/__init__.py)
- [sequoia_x/data/engine.py](sequoia_x/data/engine.py)

</details>



The `DataEngine` is the central component of the Sequoia-X data layer. It manages the lifecycle of market data, from initial database schema creation and symbol formatting to historical backfilling and high-performance parallel incremental updates. It serves as the primary interface for strategies to access OHLCV (Open, High, Low, Close, Volume) data.

### Class Initialization and Database Setup

The `DataEngine` class [sequoia_x/data/engine.py:56-57]() is initialized with a `Settings` object. Upon instantiation, it triggers the `_init_db` method to ensure the local SQLite environment is ready.

*   **Path Management**: The engine automatically creates the parent directories for the database file if they do not exist [sequoia_x/data/engine.py:65-65]().
*   **Schema Enforcement**: It executes DDL (Data Definition Language) to create the `stock_daily` table and associated indexes.

#### The stock_daily Schema
The system uses a single table to store all historical daily K-line data.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER | Primary Key (Autoincrement) |
| `symbol` | TEXT | Stock ticker (e.g., "600519") |
| `date` | TEXT | ISO format date (YYYY-MM-DD) |
| `open` | REAL | Opening price (Post-adjusted) |
| `high` | REAL | High price (Post-adjusted) |
| `low` | REAL | Low price (Post-adjusted) |
| `close` | REAL | Closing price (Post-adjusted) |
| `volume` | REAL | Trading volume |
| `turnover` | REAL | Trading amount/turnover |

**Constraints**: A `UNIQUE` index is enforced on the composite key `(symbol, date)` [sequoia_x/data/engine.py:25-25]() to prevent duplicate records for the same stock on the same day. An explicit index `idx_symbol_date` is also created to optimize retrieval performance for strategies [sequoia_x/data/engine.py:29-31]().

**Sources**: [sequoia_x/data/engine.py:14-31](), [sequoia_x/data/engine.py:59-70]()

### Symbol Formatting and Resolution

The internal storage uses pure numeric strings (e.g., "000001") for symbols. However, the `baostock` API requires a prefixed format (e.g., "sz.000001").

The `_to_baostock_code` static method [sequoia_x/data/engine.py:89-93]() handles this translation:
1.  **sh (Shanghai)**: Applied if the symbol starts with "6" or "9".
2.  **sz (Shenzhen)**: Applied to all other numeric codes.

**Sources**: [sequoia_x/data/engine.py:89-93]()

### Data Retrieval Methods

The engine provides methods to query both the local metadata and the actual price time-series.

*   **get_ohlcv(symbol)**: Retrieves the full history for a specific symbol from the local SQLite database, ordered by date [sequoia_x/data/engine.py:80-87](). It returns a `pandas.DataFrame`.
*   **get_all_symbols()**: Fetches the comprehensive list of A-share stocks currently listed (excluding indices) directly from `baostock` [sequoia_x/data/engine.py:240-254]().
*   **get_local_symbols()**: Returns a list of unique symbols currently stored in the local `stock_daily` table [sequoia_x/data/engine.py:256-261]().

**Sources**: [sequoia_x/data/engine.py:80-87](), [sequoia_x/data/engine.py:240-261]()

### Parallel Data Fetching Architecture

To handle the volume of A-share data (5000+ stocks), the engine utilizes a multiprocessing worker pattern for incremental updates.

#### _bs_fetch_batch Worker
The `_bs_fetch_batch` function [sequoia_x/data/engine.py:34-53]() is a standalone worker designed to run in a `multiprocessing.Pool`. 
1.  **Isolation**: It performs its own `bs.login()` and `bs.logout()` to ensure thread/process safety [sequoia_x/data/engine.py:37-52]().
2.  **Batching**: It processes a list of tasks, where each task is a tuple of `(symbol, bs_code, start, end)`.
3.  **Data Acquisition**: It calls `query_history_k_data_plus` with `adjustflag="1"` to ensure all retrieved prices are **post-adjusted (后复权)** [sequoia_x/data/engine.py:46-46]().

#### Data Flow: Local DB to Baostock
The following diagram illustrates how the `DataEngine` coordinates the transition from local state to external API requests.

**Data Engine Flow: Sync Logic**
```mermaid
graph TD
    subgraph "Local State (SQLite)"
        DB[("stock_daily")]
        GET_MAX["SELECT MAX(date) GROUP BY symbol"]
    end

    subgraph "Code Entity: DataEngine"
        SYNC["sync_today_bulk()"]
        FMT["_to_baostock_code()"]
        POOL["multiprocessing.Pool"]
    end

    subgraph "Worker: _bs_fetch_batch"
        BS_LOGIN["bs.login()"]
        BS_QUERY["bs.query_history_k_data_plus()"]
        BS_LOGOUT["bs.logout()"]
    end

    DB --> GET_MAX
    GET_MAX --> SYNC
    SYNC --> FMT
    FMT --> POOL
    POOL --> BS_LOGIN
    BS_LOGIN --> BS_QUERY
    BS_QUERY --> BS_LOGOUT
    BS_LOGOUT --> SYNC
    SYNC -->|INSERT/REPLACE| DB
```
**Sources**: [sequoia_x/data/engine.py:34-53](), [sequoia_x/data/engine.py:97-156]()

### Data Processing and Cleaning

Before data is committed to the database in `sync_today_bulk`, the engine performs several cleaning steps:
1.  **Type Conversion**: Converts raw strings from the API to numeric types for OHLCV columns [sequoia_x/data/engine.py:143-144]().
2.  **Missing Value Removal**: Drops rows where the `close` price is NaN [sequoia_x/data/engine.py:145-145]().
3.  **Zero Volume Filter**: Removes rows with `volume == 0`, which typically represent suspended trading days [sequoia_x/data/engine.py:146-146]().
4.  **Idempotent Insertion**: Before appending new data, it deletes existing records for the target dates to avoid unique constraint violations [sequoia_x/data/engine.py:150-151]().

**Entity Association Map**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        S1["Database Schema"]
        S2["Price Adjustment"]
        S3["Market Symbols"]
    end

    subgraph "Code Entity Space"
        E1["_CREATE_TABLE_SQL"]
        E2["adjustflag='1'"]
        E3["get_all_symbols()"]
        E4["_to_baostock_code()"]
    end

    S1 --- E1
    S2 --- E2
    S3 --- E3
    S3 --- E4
```

**Sources**: [sequoia_x/data/engine.py:14-31](), [sequoia_x/data/engine.py:46-46](), [sequoia_x/data/engine.py:89-93](), [sequoia_x/data/engine.py:143-152]()

---

# Page: Data Synchronization: Backfill and Incremental Update

# Data Synchronization: Backfill and Incremental Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sequoia_x/data/engine.py](sequoia_x/data/engine.py)
- [tests/test_data_engine.py](tests/test_data_engine.py)
- [uv.lock](uv.lock)

</details>



The Sequoia-X data layer is designed to maintain a robust, local SQLite-based historical record of A-share market data. It utilizes two distinct synchronization workflows: a sequential **Backfill** for initial population and a parallelized **Incremental Update** for daily maintenance. Both workflows leverage the `baostock` library to fetch post-adjusted (hfq) K-line data, ensuring that historical prices remain stable even after stock splits or dividends [README.md:115-117]().

## Synchronization Workflows Overview

The system distinguishes between a one-time "catch-up" operation and daily operational updates.

| Feature | Backfill (`backfill`) | Incremental Update (`sync_today_bulk`) |
|:---|:---|:---|
| **Trigger** | CLI flag `--backfill` [main.py:88]() | Default execution mode [main.py:20]() |
| **Concurrency** | Sequential (Single-threaded) [sequoia_x/data/engine.py:175]() | Parallelized (`multiprocessing.Pool`) [sequoia_x/data/engine.py:131]() |
| **Data Scope** | Entire history since `START_DATE` [sequoia_x/data/engine.py:183]() | Delta since `MAX(date)` in DB [sequoia_x/data/engine.py:107]() |
| **Typical Duration** | ~12 minutes for ~5200 stocks [README.md:68]() | ~2-3 minutes for daily delta [README.md:118]() |

### Data Flow and Entity Mapping

The following diagram illustrates how the `DataEngine` interacts with external and internal components during synchronization.

**Diagram: Data Synchronization Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        BS["BaoStock API"]
        DB["Local SQLite Store"]
        CLI["User Command"]
    end

    subgraph "Code Entity Space"
        Engine["DataEngine Class"]
        Worker["_bs_fetch_batch()"]
        Schema["stock_daily Table"]
        SyncBulk["sync_today_bulk()"]
        BF["backfill()"]
    end

    CLI -- "--backfill" --> BF
    CLI -- "default" --> SyncBulk
    BF -- "bs.login()" --> BS
    SyncBulk -- "multiprocessing.Pool" --> Worker
    Worker -- "bs.query_history_k_data_plus()" --> BS
    Worker -- "return results" --> SyncBulk
    SyncBulk -- "df.to_sql(append)" --> Schema
    BF -- "df.to_sql(append)" --> Schema
    Schema -- "UNIQUE(symbol, date)" --> DB
```
Sources: [sequoia_x/data/engine.py:34-53](), [sequoia_x/data/engine.py:56-156](), [main.py:17-22]()

---

## Sequential Backfill Logic

The `backfill()` method is responsible for the initial population of the database. It iterates through a provided list of symbols sequentially to avoid overwhelming the data provider during massive historical fetches [sequoia_x/data/engine.py:175-181]().

1.  **Last Date Check**: For every symbol, it calls `_get_last_date()` to find the latest record in `stock_daily` [sequoia_x/data/engine.py:72-78]().
2.  **Start Date Determination**: If the symbol exists, the fetch starts from `last_date + 1 day`. If not, it defaults to the `start_date` defined in `Settings` [sequoia_x/data/engine.py:183-185]().
3.  **BaoStock Query**: It converts the symbol to a BaoStock-compatible code (e.g., `sh.600000`) and requests daily frequency data with `adjustflag="1"` (post-adjustment) [sequoia_x/data/engine.py:187-195]().
4.  **Idempotent Skipping**: If the `last_date` is already equal to or greater than today, the symbol is skipped [sequoia_x/data/engine.py:177-181]().

Sources: [sequoia_x/data/engine.py:72-78](), [sequoia_x/data/engine.py:158-215]()

---

## Parallelized Incremental Update

The `sync_today_bulk()` method optimizes daily updates by parallelizing the network-bound task of fetching data for thousands of stocks [sequoia_x/data/engine.py:98-100]().

### 1. Delta Logic (MAX Date)
The engine executes a `GROUP BY symbol` query to identify the current state of the local database:
`SELECT symbol, MAX(date) FROM stock_daily GROUP BY symbol` [sequoia_x/data/engine.py:106-108]().
This ensures that only missing days (the delta) are requested from BaoStock [sequoia_x/data/engine.py:118-120]().

### 2. Multiprocessing Pool
The synchronization is distributed across a `multiprocessing.Pool` (defaulting to 8 workers) [sequoia_x/data/engine.py:128-131](). 
*   **Worker Initialization**: Each worker in `_bs_fetch_batch` must perform its own `bs.login()` because the BaoStock client state is not shared across process boundaries [sequoia_x/data/engine.py:34-37]().
*   **Chunking**: Tasks are divided into chunks and mapped to workers [sequoia_x/data/engine.py:129-132]().

### 3. Data Cleaning and Validation
Before insertion, the engine performs several cleaning steps using `pandas`:
*   **Numeric Conversion**: Columns like `open`, `high`, `low`, `close`, `volume`, and `turnover` are coerced to numeric types [sequoia_x/data/engine.py:143-144]().
*   **Null Handling**: Rows missing a `close` price are dropped [sequoia_x/data/engine.py:145]().
*   **Volume Filter**: Only rows with `volume > 0` are retained to filter out non-trading days or suspended stocks [sequoia_x/data/engine.py:146]().

Sources: [sequoia_x/data/engine.py:34-53](), [sequoia_x/data/engine.py:97-156]()

---

## Idempotent Insertion Strategy

To prevent data duplication and handle partial failures, Sequoia-X employs a "Delete-then-Insert" strategy combined with database-level constraints.

### Unique Constraints
The `stock_daily` table is defined with a composite unique index on `(symbol, date)` [sequoia_x/data/engine.py:25-30](). This prevents the same stock from having two entries for the same day, which would invalidate strategy calculations like Moving Averages.

### Insertion Flow
When writing new data, the engine follows this sequence:
1.  **Target Deletion**: For every unique date present in the new batch, it deletes existing records for those dates: `DELETE FROM stock_daily WHERE date = ?` [sequoia_x/data/engine.py:150-151]().
2.  **Bulk Append**: It uses `df.to_sql` with `if_exists="append"` and `method="multi"` for high-performance batch insertion [sequoia_x/data/engine.py:152]().

**Diagram: Idempotent Write Sequence**
```mermaid
sequenceDiagram
    participant P as Pandas DataFrame
    participant S as SQLite (stock_daily)
    
    Note over P, S: Start sync_today_bulk Transaction
    P->>P: Identify unique dates in batch
    loop For each unique date
        P->>S: DELETE FROM stock_daily WHERE date = ?
    end
    P->>S: INSERT INTO stock_daily (symbol, date, ...)
    Note over S: UNIQUE (symbol, date) Constraint Check
    S-->>P: Commit Transaction
```
Sources: [sequoia_x/data/engine.py:14-31](), [sequoia_x/data/engine.py:149-153](), [tests/test_data_engine.py:27-53]()

---

# Page: Strategy Framework

# Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [sequoia_x/strategy/__init__.py](sequoia_x/strategy/__init__.py)
- [sequoia_x/strategy/base.py](sequoia_x/strategy/base.py)

</details>



The `sequoia_x/strategy/` package implements the core quantitative logic of Sequoia-X V2. It follows an **Open-Closed Principle** design, where the system is open for extension (adding new strategies) but closed for modification of the orchestration logic. Each strategy is an independent unit that consumes market data from the `DataEngine` and produces a list of matching stock symbols for the notification layer.

### Strategy Architecture

The framework utilizes a class-based inheritance model. Every strategy inherits from a common abstract base class, ensuring a consistent interface for the `main.py` execution loop. Strategies are dependency-injected with the `DataEngine` and `Settings` singletons during instantiation.

#### Code Structure to Entity Mapping
The following diagram illustrates how the abstract definitions in the strategy package relate to the execution flow in the main entry point.

**Strategy Execution Flow**
```mermaid
graph TD
    subgraph "Entrypoint [main.py]"
        M["main()"]
        SL["strategy_list: list[BaseStrategy]"]
    end

    subgraph "Strategy Package [sequoia_x/strategy/]"
        BS["BaseStrategy (ABC)"]
        BS -- "Inherits" --> TS["TurtleTradeStrategy"]
        BS -- "Inherits" --> RS["RpsBreakoutStrategy"]
        BS -- "Inherits" --> MS["MaVolumeStrategy"]
        BS -- "Inherits" --> FS["HighTightFlagStrategy"]
        BS -- "Inherits" --> LS["LimitUpShakeoutStrategy"]
        BS -- "Inherits" --> US["UptrendLimitDownStrategy"]
    end

    M --> SL
    SL -->|"Iterates & calls .run()"| BS
    BS -->|"Returns list[str]"| M
    M -->|"Sends to webhook_key"| FN["FeishuNotifier"]
```
Sources: [sequoia_x/strategy/base.py:9-42](), [main.py:64-92]()

### Base Interface and Extensibility

All strategies must implement the `BaseStrategy` interface defined in `sequoia_x/strategy/base.py`. This contract requires:
1.  **`run()`**: An abstract method that contains the filtering logic and returns a `list[str]` of stock symbols.
2.  **`webhook_key`**: A class attribute used to route the strategy's findings to specific Feishu bots.
3.  **Dependency Injection**: The constructor accepts `engine` and `settings`, providing access to the SQLite database and environment variables.

For a deep dive into the base class contract and instructions on how to implement a custom strategy, see **[BaseStrategy Abstract Interface](#4.1)**.

Sources: [sequoia_x/strategy/base.py:9-42]()

### Concrete Strategy Implementations

The system currently includes six concrete strategies, categorized by their underlying quantitative philosophy:

#### Trend-Following Strategies
These strategies focus on price momentum and breakouts from historical price ranges.
*   **TurtleTradeStrategy**: Implements a variation of the classic Donchian Channel breakout (20-day high) combined with volume and candle shape filters.
*   **RpsBreakoutStrategy**: Utilizes Relative Price Strength (RPS) ranking over a 120-day window to identify leading stocks breaking out to new highs.

For detailed technical logic and parameters, see **[Trend-Following Strategies](#4.2)**.

Sources: [main.py:26-28](), [main.py:67-71]()

#### Pattern and Mean-Reversion Strategies
These strategies look for specific technical chart patterns or reversals from extreme price movements.
*   **MaVolumeStrategy**: A "Golden Cross" strategy focusing on MA5/MA20 crossovers accompanied by significant volume surges.
*   **HighTightFlagStrategy**: Searches for the "High Tight Flag" pattern characterized by 100% momentum followed by a tight consolidation on shrinking volume.
*   **LimitUpShakeoutStrategy**: Identifies stocks that hit a limit-up and subsequently undergo a "shakeout" candle to trap weak hands.
*   **UptrendLimitDownStrategy**: A mean-reversion play looking for limit-down events occurring within a broader established uptrend.

For implementation details and specific indicators used by these strategies, see **[Pattern and Mean-Reversion Strategies](#4.3)**.

Sources: [main.py:23-27](), [main.py:66-70]()

### Strategy Integration Map

The following diagram maps the strategy classes to their specific notification routing keys used in the configuration layer.

**Strategy to Webhook Routing**
```mermaid
classDiagram
    class BaseStrategy {
        +webhook_key: str = "default"
        +run() list[str]
    }
    class MaVolumeStrategy {
        +webhook_key: str = "ma_volume"
    }
    class TurtleTradeStrategy {
        +webhook_key: str = "turtle"
    }
    class RpsBreakoutStrategy {
        +webhook_key: str = "rps"
    }
    
    BaseStrategy <|-- MaVolumeStrategy
    BaseStrategy <|-- TurtleTradeStrategy
    BaseStrategy <|-- RpsBreakoutStrategy
```
Sources: [sequoia_x/strategy/base.py:20-20](), [main.py:85-89]()

---

# Page: BaseStrategy Abstract Interface

# BaseStrategy Abstract Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/strategy/__init__.py](sequoia_x/strategy/__init__.py)
- [sequoia_x/strategy/base.py](sequoia_x/strategy/base.py)

</details>



The `BaseStrategy` abstract interface defines the formal contract for all quantitative stock selection logic within the Sequoia-X framework. It ensures that the execution engine can interact with diverse strategies—ranging from trend-following to mean-reversion—using a uniform API for initialization and execution.

## The Strategy Contract

All concrete strategies in Sequoia-X must inherit from `BaseStrategy`, which is an Abstract Base Class (ABC) [sequoia_x/strategy/base.py:9-18](). This architecture enforces a strict separation between the data acquisition layer (`DataEngine`) and the analytical logic.

### Dependency Injection
The constructor of `BaseStrategy` utilizes dependency injection to provide the strategy with necessary infrastructure [sequoia_x/strategy/base.py:22-31]():
*   **`engine: DataEngine`**: Provides methods to query historical OHLCV data from the local SQLite database.
*   **`settings: Settings`**: Grants access to global configuration, such as date ranges or strategy-specific parameters.

### Abstract Method: `run()`
The primary obligation of a subclass is to implement the `run()` method [sequoia_x/strategy/base.py:33-42]():
*   **Signature**: `def run(self) -> list[str]:`
*   **Return Value**: A list of strings representing stock symbols (e.g., `['000001', '600519']`) that satisfied the strategy's criteria on the current execution date.
*   **Behavior**: If no stocks meet the criteria, it must return an empty list `[]`.

### Notification Routing: `webhook_key`
The `webhook_key` class attribute is a critical component for notification dispatching [sequoia_x/strategy/base.py:14-20]():
*   **Default**: Set to `"default"`, which maps to the primary `FEISHU_WEBHOOK_URL` in the environment configuration.
*   **Customization**: Subclasses can override this (e.g., `webhook_key = "turtle_trade"`) to route alerts to specific Feishu/Lark channels. The system resolves this key by looking for environment variables prefixed with `STRATEGY_WEBHOOK_`.

---

## Strategy Interaction Diagram

The following diagram illustrates how the `BaseStrategy` acts as the bridge between the data layer and the notification layer during the daily execution pipeline.

**Strategy Execution Data Flow**
```mermaid
graph TD
    subgraph "Core Infrastructure"
        SETTINGS["Settings (sequoia_x.core.config)"]
    end

    subgraph "Data Layer"
        ENGINE["DataEngine (sequoia_x.data.engine)"]
    end

    subgraph "Strategy Layer"
        BASE["BaseStrategy (ABC)"]
        CONCRETE["ConcreteStrategy (Implementation)"]
    end

    subgraph "Notification Layer"
        NOTIFIER["FeishuNotifier (sequoia_x.notify.feishu)"]
    end

    SETTINGS -->|Injected into| BASE
    ENGINE -->|Injected into| BASE
    BASE <|-- CONCRETE

    CONCRETE -->|Calls| ENGINE_GET["engine.get_ohlcv()"]
    ENGINE_GET -->|Returns| DATA["Market Data"]
    DATA -->|Processed by| CONCRETE_RUN["ConcreteStrategy.run()"]
    CONCRETE_RUN -->|Returns| SYMBOLS["list[str] (Stock Codes)"]
    
    SYMBOLS -->|Passed to| NOTIFIER
    CONCRETE -->|webhook_key| NOTIFIER
```
**Sources:** [sequoia_x/strategy/base.py:9-42](), [sequoia_x/strategy/__init__.py:1-2]()

---

## Class Structure and Implementation

The following diagram maps the Python class structure to the logical components of the strategy interface.

**BaseStrategy Entity Mapping**
```mermaid
classDiagram
    class "BaseStrategy" {
        <<Abstract>>
        +str webhook_key
        +DataEngine engine
        +Settings settings
        +__init__(engine, settings)
        +run() list[str]*
    }

    class "DataEngine" {
        +get_ohlcv(symbol, start, end)
        +get_local_symbols()
    }

    class "Settings" {
        +get_webhook_url(key)
    }

    BaseStrategy --> DataEngine : Uses for Data
    BaseStrategy --> Settings : Uses for Config
    
    note for BaseStrategy "webhook_key: used by FeishuNotifier\nto select the target bot."
    note for BaseStrategy "run(): abstract method where\nselection logic resides."
```
**Sources:** [sequoia_x/strategy/base.py:9-42]()

---

## Adding a New Strategy

To extend the system with a new selection algorithm, follow these steps:

1.  **Inherit**: Create a new class in the `sequoia_x/strategy/` directory inheriting from `BaseStrategy`.
2.  **Define Key**: Set a unique `webhook_key` if you wish to route results to a specific Feishu bot.
3.  **Implement Logic**: Override the `run()` method. Typically, this involves:
    *   Fetching the list of symbols via `self.engine.get_local_symbols()`.
    *   Iterating through symbols and calling `self.engine.get_ohlcv()` to get historical price/volume data.
    *   Applying mathematical filters (e.g., Moving Averages, RSI, Volume surges).
4.  **Register**: Import and instantiate the strategy in the main execution loop (typically in `main.py`).

| Attribute/Method | Type | Description |
| :--- | :--- | :--- |
| `webhook_key` | `str` | The lookup key for the notification webhook. Defaults to `"default"`. |
| `engine` | `DataEngine` | Instance providing access to the SQLite market database. |
| `settings` | `Settings` | Instance providing access to `.env` and system configurations. |
| `run()` | `abstractmethod` | Returns the list of symbols identified by the strategy. |

**Sources:** [sequoia_x/strategy/base.py:9-42]()

---

# Page: Trend-Following Strategies

# Trend-Following Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/strategy/rps_breakout.py](sequoia_x/strategy/rps_breakout.py)
- [sequoia_x/strategy/turtle_trade.py](sequoia_x/strategy/turtle_trade.py)

</details>



Trend-following strategies in Sequoia-X focus on identifying stocks exhibiting strong upward momentum and price breakouts. The system implements two primary strategies in this category: the **TurtleTradeStrategy**, which utilizes a classic 20-day breakout with modern filters, and the **RpsBreakoutStrategy**, which leverages Relative Price Strength (RPS) to find the top performers in the market.

## TurtleTradeStrategy

The `TurtleTradeStrategy` is an adaptation of the classic Turtle Trading rules, specifically optimized for the A-share market to filter out "fake breakouts" and low-liquidity traps. It focuses on short-term price breakouts supported by significant trading volume.

### Implementation Logic
The strategy follows a vectorized approach to evaluate all locally stored symbols. It requires a minimum of 21 bars of historical data to calculate the 20-day rolling high [sequoia_x/strategy/turtle_trade.py:24-24]().

**Selection Criteria:**
1.  **Price Breakout**: The current closing price must be higher than the maximum high of the previous 20 trading days [sequoia_x/strategy/turtle_trade.py:40-49]().
2.  **Liquidity Filter**: The daily turnover must exceed 100,000,000 CNY to ensure the stock is liquid enough for institutional or serious retail participation [sequoia_x/strategy/turtle_trade.py:51-51]().
3.  **Candle Filter (Anti-Trap)**:
    *   **Real Gain**: The closing price must be higher than the previous day's closing price [sequoia_x/strategy/turtle_trade.py:55-55]().
    *   **Positive Entity**: The closing price must be higher than the opening price (red candle), preventing "high-open, low-close" bearish signals [sequoia_x/strategy/turtle_trade.py:54-54]().

### Data Flow and Processing
The strategy retrieves OHLCV data via the `DataEngine` and performs calculations using `pandas`.

| Step | Operation | Code Entity |
| :--- | :--- | :--- |
| 1 | Fetch Symbols | `self.engine.get_local_symbols()` |
| 2 | Fetch OHLCV | `self.engine.get_ohlcv(symbol)` |
| 3 | Calculate 20d High | `df["high"].shift(1).rolling(20).max()` |
| 4 | Apply Filters | Logical AND of `breakout`, `liquid`, `is_yang`, and `is_up` |
| 5 | Sorting | `candidates.sort(key=lambda x: x[1], reverse=True)` |

**Sources:**
- [sequoia_x/strategy/turtle_trade.py:11-70]()
- [sequoia_x/strategy/base.py:11-16]()

---

## RpsBreakoutStrategy

The `RpsBreakoutStrategy` identifies stocks with extreme momentum relative to the rest of the market. It calculates the Relative Price Strength (RPS) over a 120-day period and selects stocks that are both in the top percentile of performers and near their recent highs.

### Technical Indicators
- **RPS (Relative Price Strength)**: A percentile ranking of a stock's price change over a specific period (120 days) compared to all other stocks in the database [sequoia_x/strategy/rps_breakout.py:31-39]().
- **Rolling High**: The maximum price reached over the last 120 days [sequoia_x/strategy/rps_breakout.py:43-46]().

### Selection Logic
1.  **Momentum Ranking**: The strategy calculates the price change percentage over 120 days for all stocks and assigns an RPS score from 0 to 100. Only stocks with an `rps >= 90` are considered [sequoia_x/strategy/rps_breakout.py:39-40]().
2.  **Proximity to High**: A "breakout" is defined as the current closing price being at least 90% of the 120-day rolling high [sequoia_x/strategy/rps_breakout.py:52-52]().

### Database Interaction
Unlike the Turtle strategy which iterates per symbol, the RPS strategy performs a bulk read of the `stock_daily` table to calculate cross-sectional rankings [sequoia_x/strategy/rps_breakout.py:18-19]().

**Sources:**
- [sequoia_x/strategy/rps_breakout.py:9-56]()

---

## System Integration and Routing

Both strategies inherit from `BaseStrategy` and define a unique `webhook_key`. This key determines which Feishu bot receives the alerts based on the configuration in `.env`.

### Strategy to Webhook Mapping
| Strategy Class | `webhook_key` | Expected Env Var |
| :--- | :--- | :--- |
| `TurtleTradeStrategy` | `"turtle"` | `STRATEGY_WEBHOOK_TURTLE` |
| `RpsBreakoutStrategy` | `"rps"` | `STRATEGY_WEBHOOK_RPS` |

### Code Entity Relationship Diagram
This diagram illustrates how the strategy classes interact with the `DataEngine` and the notification routing system.

```mermaid
graph TD
    subgraph "Strategy Layer"
        TTS["TurtleTradeStrategy"]
        RPS["RpsBreakoutStrategy"]
        BASE["BaseStrategy (ABC)"]
    end

    subgraph "Data Layer"
        DE["DataEngine"]
        DB[("SQLite: stock_daily")]
    end

    subgraph "Notification Layer"
        FN["FeishuNotifier"]
        SET["Settings (Config)"]
    end

    TTS -- "inherits" --> BASE
    RPS -- "inherits" --> BASE
    
    TTS -- "calls get_ohlcv()" --> DE
    RPS -- "read_sql()" --> DB
    
    TTS -- "webhook_key: 'turtle'" --> SET
    RPS -- "webhook_key: 'rps'" --> SET
    
    SET -- "get_webhook_url()" --> FN
    FN -- "POST Card" --> Webhook["Feishu Webhook Endpoint"]

    style BASE stroke-dasharray: 5 5
```

**Sources:**
- [sequoia_x/strategy/base.py:11-30]()
- [sequoia_x/strategy/turtle_trade.py:23-23]()
- [sequoia_x/strategy/rps_breakout.py:12-12]()
- [sequoia_x/core/config.py:45-56]()

### Execution Logic Diagram
This diagram bridges the natural language "Strategy Logic" to the specific code functions and variables used during execution.

```mermaid
sequenceDiagram
    participant M as main.py
    participant S as Strategy Instance
    participant E as DataEngine
    participant F as FeishuNotifier

    M->>S: run()
    
    alt TurtleTradeStrategy
        S->>E: get_local_symbols()
        loop for each symbol
            S->>E: get_ohlcv(symbol)
            S->>S: Calculate last["high_20"]
            S->>S: Check liquid & is_yang & is_up
        end
    else RpsBreakoutStrategy
        S->>E: Connect to db_path
        S->>S: pct_change.rank(pct=True)
        S->>S: Filter rps >= 90
    end

    S-->>M: return selected_symbols: list[str]
    M->>F: send(strategy_name, selected_symbols)
```

**Sources:**
- [sequoia_x/strategy/turtle_trade.py:26-67]()
- [sequoia_x/strategy/rps_breakout.py:16-56]()
- [main.py:65-75]()

---

# Page: Pattern and Mean-Reversion Strategies

# Pattern and Mean-Reversion Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/strategy/high_tight_flag.py](sequoia_x/strategy/high_tight_flag.py)
- [sequoia_x/strategy/limit_up_shakeout.py](sequoia_x/strategy/limit_up_shakeout.py)
- [sequoia_x/strategy/ma_volume.py](sequoia_x/strategy/ma_volume.py)
- [sequoia_x/strategy/uptrend_limit_down.py](sequoia_x/strategy/uptrend_limit_down.py)

</details>



This section covers the implementation of four specific technical strategies in Sequoia-X: `MaVolumeStrategy`, `HighTightFlagStrategy`, `LimitUpShakeoutStrategy`, and `UptrendLimitDownStrategy`. Unlike trend-following breakouts, these strategies focus on specific price-volume patterns and mean-reversion opportunities within established trends.

## Strategy Overview

All strategies in this section inherit from the `BaseStrategy` interface and utilize vectorized pandas operations for performance. They are designed to run during the daily pipeline, scanning the local SQLite database for specific technical setups.

### Implementation Logic Flow

The following diagram illustrates the common data flow for these pattern-based strategies, mapping the logical conditions to the code entities.

**Pattern Strategy Execution Flow**

```mermaid
graph TD
    subgraph "Data Acquisition"
        A["DataEngine.get_local_symbols()"] --> B["Symbol Loop"]
        B --> C["DataEngine.get_ohlcv(symbol)"]
    end

    subgraph "Strategy Logic (Code Entities)"
        C --> D{"Check _MIN_BARS"}
        D -- "Pass" --> E["Vectorized Indicators"]
        E --> F["Condition Evaluation"]
        
        subgraph "Specific Classes"
            E1["MaVolumeStrategy: MA5/MA20/VolMA20"]
            E2["HighTightFlagStrategy: Max/Min Windowing"]
            E3["LimitUpShakeoutStrategy: iloc[-3:-1] Slicing"]
            E4["UptrendLimitDownStrategy: MA20/MA60"]
        end
    end

    subgraph "Output"
        F -- "Match" --> G["Append to selected list"]
        G --> H["Return list[str]"]
    end

    style E1 stroke-dasharray: 5 5
    style E2 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
    style E4 stroke-dasharray: 5 5
```

**Sources:** [sequoia_x/strategy/ma_volume.py:31-38](), [sequoia_x/strategy/high_tight_flag.py:33-40](), [sequoia_x/strategy/limit_up_shakeout.py:34-41](), [sequoia_x/strategy/uptrend_limit_down.py:33-40]()

---

## 1. MaVolumeStrategy (MA Golden Cross + Volume)

The `MaVolumeStrategy` identifies a classic "Golden Cross" of short-term and medium-term moving averages, confirmed by a significant surge in trading volume.

*   **Webhook Key:** `ma_volume` [sequoia_x/strategy/ma_volume.py:22-22]()
*   **Minimum Bars:** 20 [sequoia_x/strategy/ma_volume.py:37-37]()

### Technical Conditions
| Condition | Logic | Code Implementation |
| :--- | :--- | :--- |
| **Golden Cross** | MA5 crosses above MA20 | `(prev_ma5 < prev_ma20) & (last_ma5 > last_ma20)` |
| **Volume Surge** | Current volume > 1.5x of 20-day average | `last_vol > last_vol_ma20 * 1.5` |

**Sources:** [sequoia_x/strategy/ma_volume.py:11-22](), [sequoia_x/strategy/ma_volume.py:41-53]()

---

## 2. HighTightFlagStrategy (Momentum Consolidation)

The `HighTightFlagStrategy` targets stocks that have shown explosive growth followed by a tight, low-volume consolidation (the "flag" pattern).

*   **Webhook Key:** `flag` [sequoia_x/strategy/high_tight_flag.py:23-23]()
*   **Minimum Bars:** 40 [sequoia_x/strategy/high_tight_flag.py:24-24]()

### Technical Conditions
1.  **Strong Momentum:** Price increase > 60% within the last 40 days (`high40 / low40 > 1.6`) [sequoia_x/strategy/high_tight_flag.py:55-55]().
2.  **Extreme Consolidation:** Price amplitude < 15% within the last 10 days (`high10 / low10 < 1.15`) [sequoia_x/strategy/high_tight_flag.py:57-57]().
3.  **High-Level Support:** Recent lows must not drop below 80% of the 40-day high (`low10 >= high40 * 0.8`) [sequoia_x/strategy/high_tight_flag.py:59-59]().
4.  **Volume Shrinkage:** Today's volume < 60% of the 20-day average volume [sequoia_x/strategy/high_tight_flag.py:61-62]().

**Sources:** [sequoia_x/strategy/high_tight_flag.py:11-24](), [sequoia_x/strategy/high_tight_flag.py:43-62]()

---

## 3. LimitUpShakeoutStrategy (Bearish Shakeout)

The `LimitUpShakeoutStrategy` looks for a specific "shakeout" pattern: a limit-up day followed by a high-volume bearish candle that fails to break the support of the previous day's close.

*   **Webhook Key:** `shakeout` [sequoia_x/strategy/limit_up_shakeout.py:24-24]()
*   **Minimum Bars:** 3 [sequoia_x/strategy/limit_up_shakeout.py:25-25]()

### Implementation Detail
The strategy uses `df.iloc[-3]`, `df.iloc[-2]`, and `df.iloc[-1]` to inspect the price action of the day before yesterday, yesterday, and today respectively.

**Shakeout Condition Mapping**

```mermaid
graph LR
    subgraph "Data Slices"
        P2["prev2 (T-2)"]
        P1["prev1 (T-1)"]
        TD["today (T)"]
    end

    subgraph "Logic Checks"
        C1["Limit Up: P1.close >= P2.close * 1.095"]
        C2["Bearish: TD.close < TD.open"]
        C3["Volume: TD.vol > P1.vol * 2.0"]
        C4["Support: TD.low >= P1.close"]
    end

    P2 --> C1
    P1 --> C1
    P1 --> C3
    P1 --> C4
    TD --> C2
    TD --> C3
    TD --> C4
```

**Sources:** [sequoia_x/strategy/limit_up_shakeout.py:44-55]()

---

## 4. UptrendLimitDownStrategy (Mean-Reversion)

The `UptrendLimitDownStrategy` is a mean-reversion strategy designed to catch "over-reactions" or "accidental" limit-downs within a strong uptrend.

*   **Webhook Key:** `limit_down` [sequoia_x/strategy/uptrend_limit_down.py:23-23]()
*   **Minimum Bars:** 60 [sequoia_x/strategy/uptrend_limit_down.py:24-24]()

### Technical Conditions
*   **Uptrend Confirmation:** Yesterday's 20-day MA must be above the 60-day MA (`prev["ma20"] > prev["ma60"]`) [sequoia_x/strategy/uptrend_limit_down.py:54-54]().
*   **Limit Down:** Today's close is at or below a 9.5% drop from yesterday's close (`today["close"] <= prev["close"] * 0.905`) [sequoia_x/strategy/uptrend_limit_down.py:56-56]().
*   **Panic Volume:** Today's volume is > 2x the 20-day average volume, indicating a potential climax or washout [sequoia_x/strategy/uptrend_limit_down.py:57-57]().

**Sources:** [sequoia_x/strategy/uptrend_limit_down.py:11-24](), [sequoia_x/strategy/uptrend_limit_down.py:43-57]()

---

## Error Handling and Logging

Each strategy implementation wraps the per-symbol calculation in a `try...except` block to ensure that a failure in one stock's data (e.g., zero volume or missing indicators) does not halt the entire scanning process.

*   **Logging:** Failures are logged as warnings using `logger.warning()` including the symbol and the exception message [sequoia_x/strategy/ma_volume.py:58-60](), [sequoia_x/strategy/high_tight_flag.py:67-69]().
*   **Summary:** Upon completion, the `run()` method logs the total number of stocks selected for that strategy [sequoia_x/strategy/ma_volume.py:62-62](), [sequoia_x/strategy/limit_up_shakeout.py:64-64]().

**Sources:** [sequoia_x/strategy/ma_volume.py:58-63](), [sequoia_x/strategy/high_tight_flag.py:67-72](), [sequoia_x/strategy/limit_up_shakeout.py:60-65](), [sequoia_x/strategy/uptrend_limit_down.py:62-67]()

---

# Page: Notification Layer

# Notification Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/notify/__init__.py](sequoia_x/notify/__init__.py)
- [sequoia_x/notify/feishu.py](sequoia_x/notify/feishu.py)

</details>



The Notification Layer, implemented in the `sequoia_x/notify/` package, is responsible for formatting strategy outputs into human-readable interactive cards and delivering them to Feishu (Lark) communication channels. It serves as the final stage of the Sequoia-X pipeline, bridging the gap between raw stock symbols and actionable investor alerts.

## Overview

The notification system is centered around the `FeishuNotifier` class [sequoia_x/notify/feishu.py:14-14](). It transforms lists of stock symbols into structured JSON payloads compatible with the Feishu Webhook API. The layer supports dynamic routing, allowing different strategies to broadcast their results to specific chat groups based on configuration.

### System Data Flow: From Symbols to Cards

The following diagram illustrates how the `FeishuNotifier` processes data and interacts with external services to build a notification.

**Notification Construction and Delivery Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User in Feishu Group"]
        Xueqiu["Xueqiu (Snowball) Website"]
    end

    subgraph "Code Entity Space"
        Strategy["Strategy.run() Output"]
        Notifier["FeishuNotifier.send()"]
        Builder["FeishuNotifier._build_card()"]
        Resolver["FeishuNotifier._get_stock_names()"]
        XQFormatter["FeishuNotifier._to_xueqiu_code()"]
        BaoStock["baostock.query_stock_basic()"]
    end

    Strategy -- "List[symbols]" --> Notifier
    Notifier --> Builder
    Builder --> Resolver
    Resolver -- "API Request" --> BaoStock
    BaoStock -- "Stock Names" --> Resolver
    Builder --> XQFormatter
    XQFormatter -- "SH/SZ/BJ Codes" --> Builder
    Builder -- "interactive card" --> Notifier
    Notifier -- "HTTP POST" --> User
    User -- "Click Markdown Link" --> Xueqiu
```
**Sources:** [sequoia_x/notify/feishu.py:14-141]()

---

## Core Components

### FeishuNotifier: Card Building and Delivery
The `FeishuNotifier` handles the lifecycle of a notification, including data enrichment and HTTP delivery. Key responsibilities include:
*   **Data Enrichment**: Using `_get_stock_names()` to resolve raw symbols (e.g., `600000`) into Chinese company names via the `baostock` library [sequoia_x/notify/feishu.py:41-53]().
*   **Card Formatting**: The `_build_card()` method constructs an "interactive" message type featuring a blue header, summary statistics (date and count), and a Markdown-formatted list of stocks [sequoia_x/notify/feishu.py:55-95]().
*   **External Linking**: Stock codes are converted to Snowball (Xueqiu) compatible formats (e.g., `SH600000`) using `_to_xueqiu_code()` to provide direct deep-linking for users [sequoia_x/notify/feishu.py:32-38]().

For a detailed breakdown of the card schema and error handling, see **[FeishuNotifier: Card Building and Delivery](#5.1)**.

### Webhook Routing Model
The notification layer does not use a single hardcoded endpoint. Instead, it utilizes a routing model that maps strategies to specific webhooks:
*   **Strategy Association**: Every strategy defines a `webhook_key`.
*   **Dynamic Lookup**: The `FeishuNotifier` calls `self.settings.get_webhook_url(webhook_key)` to retrieve the target URL [sequoia_x/notify/feishu.py:117-117]().
*   **Fallback Logic**: If no specific environment variable is found for a strategy, the system falls back to a global default `FEISHU_WEBHOOK_URL` [sequoia_x/notify/feishu.py:15-20]().

For details on configuring environment variables for routing, see **[Webhook Routing Model](#5.2)**.

---

## Code Entity Mapping

The following diagram maps the logical notification process to the specific class methods and external dependencies.

**Entity Mapping: Notification Logic**
```mermaid
classDiagram
    class FeishuNotifier {
        +send(symbols, strategy_name, webhook_key)
        -_build_card(symbols, strategy_name)
        -_get_stock_names(symbols)
        -_to_xueqiu_code(code)
    }

    class Settings {
        +get_webhook_url(webhook_key)
    }

    class External_API {
        <<Service>>
        baostock
        Feishu_Webhook
    }

    FeishuNotifier ..> Settings : "resolves URL"
    FeishuNotifier ..> External_API : "fetches names & posts JSON"
```
**Sources:** [sequoia_x/notify/feishu.py:14-141](), [sequoia_x/core/config.py:1-70]()

## Implementation Details

| Feature | Description | File Reference |
| :--- | :--- | :--- |
| **Response Validation** | Checks both HTTP 200 and Feishu internal `code == 0`. | [sequoia_x/notify/feishu.py:131-131]() |
| **Error Handling** | Catches `requests.RequestException` and logs errors without crashing the main process. | [sequoia_x/notify/feishu.py:139-140]() |
| **Message Type** | Uses `interactive` (Card) rather than `text` for better readability. | [sequoia_x/notify/feishu.py:68-68]() |
| **Market Support** | Logic for SH (Shanghai), SZ (Shenzhen), and BJ (Beijing) exchanges. | [sequoia_x/notify/feishu.py:32-38]() |

**Sources:** [sequoia_x/notify/feishu.py:1-141]()

---

# Page: FeishuNotifier: Card Building and Delivery

# FeishuNotifier: Card Building and Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [sequoia_x/notify/feishu.py](sequoia_x/notify/feishu.py)

</details>



The `FeishuNotifier` class in `sequoia_x/notify/feishu.py` is responsible for transforming raw stock selection results into rich, interactive messages for the Feishu (Lark) platform. It handles data enrichment (resolving stock names), URL formatting for external research links, and robust HTTP delivery with multi-tier verification.

### Core Architecture and Data Flow

The notification process begins after a strategy execution completes. The `FeishuNotifier` consumes a list of stock symbols and a strategy name, constructs a JSON payload conforming to Feishu's "interactive card" schema, and dispatches it via a Webhook.

**Notification Logic Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Strategy Selection Result"] --> B["Build Message Card"]
        B --> C["Send to Feishu Bot"]
    end

    subgraph "Code Entity Space"
        direction TB
        S["Strategy.run()"] -- "list[str]" --> FN_SEND["FeishuNotifier.send()"]
        FN_SEND --> BC["FeishuNotifier._build_card()"]
        BC --> GSN["FeishuNotifier._get_stock_names()"]
        BC --> TXC["FeishuNotifier._to_xueqiu_code()"]
        GSN -- "baostock query" --> BS["baostock.query_stock_basic"]
        FN_SEND -- "POST JSON" --> FW["Feishu Webhook API"]
    end

    S -.-> FN_SEND
```
**Sources:** [sequoia_x/notify/feishu.py:14-20](), [sequoia_x/notify/feishu.py:97-102]()

---

### Card Construction Logic

The `_build_card` method generates a structured interactive card. This involves two primary enrichment steps: resolving human-readable names and creating deep links to the Snowball (Xueqiu) financial platform.

#### 1. Stock Name Resolution (`_get_stock_names`)
Because strategy results contain only raw numeric codes (e.g., `600519`), the notifier uses the `baostock` library to fetch current security names.
- It determines the market prefix (`sh` for 6/9, `sz` for others) [sequoia_x/notify/feishu.py:47-48]().
- It executes `bs.query_stock_basic` to retrieve the name [sequoia_x/notify/feishu.py:48-51]().
- The results are cached in a dictionary mapping `code -> name` for the current batch [sequoia_x/notify/feishu.py:45-53]().

#### 2. Snowball URL Formatting (`_to_xueqiu_code`)
To facilitate immediate research, each stock is formatted as a Markdown link to its Snowball page.
- **Rules:**
  - `6...` codes map to `SH` [sequoia_x/notify/feishu.py:34-35]().
  - `4...` or `8...` codes (Beijing Stock Exchange) map to `BJ` [sequoia_x/notify/feishu.py:36-37]().
  - All others map to `SZ` [sequoia_x/notify/feishu.py:38-38]().

#### 3. Interactive Card Schema
The final payload is an `interactive` message type [sequoia_x/notify/feishu.py:68]().
- **Header:** Uses a "blue" template with the strategy name and a broadcast icon [sequoia_x/notify/feishu.py:70-76]().
- **Summary Section:** Displays the execution date, strategy name, and total count of selected stocks [sequoia_x/notify/feishu.py:77-84]().
- **List Section:** A Markdown-formatted list of clickable links. If no stocks are found, it displays "（无选股结果）" [sequoia_x/notify/feishu.py:65-92]().

**Sources:** [sequoia_x/notify/feishu.py:31-95]()

---

### Delivery and Response Verification

The `send()` method manages the network interaction with the Feishu Webhook. It implements a "fail-silent" approach regarding exceptions to ensure that a notification failure does not crash the entire stock selection pipeline.

#### Two-Tier Verification
Feishu Webhooks can return a successful HTTP status even if the message delivery failed at the application level. `FeishuNotifier` checks both:
1.  **HTTP Layer:** Ensures `resp.status_code == 200` [sequoia_x/notify/feishu.py:131]().
2.  **Application Layer:** Parses the JSON response and verifies that the Feishu internal `code` is `0` [sequoia_x/notify/feishu.py:130-131]().

#### Webhook Routing
The notifier utilizes the `Settings` object to determine the destination URL. It uses the `webhook_key` provided by the strategy to look up a specific bot URL (e.g., `STRATEGY_WEBHOOK_TURTLE` in `.env`). If no specific key is found, it falls back to the global `FEISHU_WEBHOOK_URL` [sequoia_x/notify/feishu.py:101-117]().

**Response Handling Logic**

| Outcome | Verification Condition | Action |
| :--- | :--- | :--- |
| **Success** | `status_code == 200` AND `json["code"] == 0` | Log INFO with stock count [sequoia_x/notify/feishu.py:136-137]() |
| **App Failure** | `status_code == 200` BUT `json["code"] != 0` | Log ERROR with full response text [sequoia_x/notify/feishu.py:131-135]() |
| **HTTP Failure** | `status_code != 200` | Log ERROR with status code [sequoia_x/notify/feishu.py:131-135]() |
| **Network Error** | `requests.RequestException` raised | Log ERROR with exception details [sequoia_x/notify/feishu.py:139-140]() |

**Sources:** [sequoia_x/notify/feishu.py:97-141](), [.env.example:7-17]()

---

### Technical Summary

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Entry Point** | Public method to trigger notification | `FeishuNotifier.send()` [sequoia_x/notify/feishu.py:97]() |
| **Data Enrichment** | Fetch stock names from Baostock | `FeishuNotifier._get_stock_names()` [sequoia_x/notify/feishu.py:41]() |
| **Link Generation** | Format codes for Snowball URLs | `FeishuNotifier._to_xueqiu_code()` [sequoia_x/notify/feishu.py:31]() |
| **Payload Builder** | Construct Feishu JSON Schema | `FeishuNotifier._build_card()` [sequoia_x/notify/feishu.py:55]() |
| **Routing** | Resolve Webhook URL via Settings | `Settings.get_webhook_url()` called in `send()` [sequoia_x/notify/feishu.py:117]() |

**Sources:** [sequoia_x/notify/feishu.py:14-141]()

---

# Page: Webhook Routing Model

# Webhook Routing Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [sequoia_x/core/config.py](sequoia_x/core/config.py)
- [sequoia_x/notify/feishu.py](sequoia_x/notify/feishu.py)

</details>



The **Webhook Routing Model** defines how Sequoia-X directs stock selection results from different strategies to specific Feishu (Lark) chat groups. This allows users to segregate high-frequency signals from long-term trend signals by routing them to different notification bots based on the strategy's unique identifier.

## Overview of Routing Logic

The system employs a tiered lookup mechanism to resolve a Webhook URL for any given strategy. Every strategy class defines a `webhook_key` attribute [sequoia_x/strategy/base.py:16-16](). The `FeishuNotifier` uses this key to query the `Settings` object, which determines the final destination URL.

### Data Flow: Strategy to Bot

The following diagram illustrates the flow from a strategy execution to the final HTTP POST request.

**Strategy Notification Data Flow**
```mermaid
graph TD
    subgraph "Strategy Space"
        S["BaseStrategy.run()"] -- "returns list[str]" --> M["main.py"]
        K["webhook_key"] -- "identifies target" --> M
    end

    subgraph "Code Entity Space"
        M -- "calls send(symbols, name, key)" --> FN["FeishuNotifier.send()"]
        FN -- "calls get_webhook_url(key)" --> ST["Settings.get_webhook_url()"]
        ST -- "1. Check strategy_webhooks dict" --> URL["Resolved URL"]
        ST -- "2. Fallback to feishu_webhook_url" --> URL
    end

    subgraph "External API"
        URL -- "HTTP POST (JSON Card)" --> FB["Feishu Webhook API"]
    end
```
**Sources:** [sequoia_x/notify/feishu.py:97-117](), [sequoia_x/core/config.py:59-71]()

---

## Configuration Mechanism

The routing relies on environment variables defined in the `.env` file or the system shell. The system uses `pydantic-settings` to manage these values.

### Environment Variable Mapping
The `Settings` class dynamically scans for environment variables with the `STRATEGY_WEBHOOK_` prefix during initialization [sequoia_x/core/config.py:49-54]().

| Variable Prefix | Logic | Example |
|:---|:---|:---|
| `FEISHU_WEBHOOK_URL` | Global fallback URL (Required) [sequoia_x/core/config.py:9-9]() | `https://open.feishu.cn/.../default-token` |
| `STRATEGY_WEBHOOK_<KEY>` | Per-strategy override (Optional) [sequoia_x/core/config.py:52-54]() | `STRATEGY_WEBHOOK_TURTLE=https://...` |

### Settings Resolution Logic
The `Settings.get_webhook_url(webhook_key)` method implements the following priority:
1.  **Specific Override**: Checks if `webhook_key` exists as a key in the `strategy_webhooks` dictionary [sequoia_x/core/config.py:71-71]().
2.  **Global Fallback**: If no specific key is found, it returns the mandatory `feishu_webhook_url` [sequoia_x/core/config.py:71-71]().

**Sources:** [sequoia_x/core/config.py:45-71](), [.env.example:7-17]()

---

## Implementation Details

### The FeishuNotifier Class
The `FeishuNotifier` is responsible for the final delivery. It does not contain hardcoded URLs; instead, it is injected with the `Settings` singleton [sequoia_x/notify/feishu.py:22-29]().

**Key Routing Function:** `FeishuNotifier.send()`
The `send` method accepts a `webhook_key` parameter (defaulting to `"default"`) [sequoia_x/notify/feishu.py:101-102](). It uses this key to fetch the URL from settings before building the interactive card payload [sequoia_x/notify/feishu.py:117-118]().

**Bot Routing Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Env["Environment Config"]
        Route["Routing Logic"]
        Msg["Notification Message"]
    end

    subgraph "Code Entity Space"
        Env --> S["Settings class (config.py)"]
        S -- "strategy_webhooks" --> R["get_webhook_url()"]
        Route --> R
        R --> FN["FeishuNotifier.send() (feishu.py)"]
        Msg --> BC["_build_card()"]
        BC --> FN
    end
```
**Sources:** [sequoia_x/notify/feishu.py:14-118](), [sequoia_x/core/config.py:6-10]()

### Error Handling and Verification
The routing model includes verification of the delivery status. Because Feishu's Webhook API might return an HTTP 200 even if the application-level delivery fails, the notifier checks the internal JSON response:
*   **HTTP Check**: Verifies `resp.status_code == 200` [sequoia_x/notify/feishu.py:131-131]().
*   **Application Check**: Verifies the Feishu-specific `code == 0` in the response body [sequoia_x/notify/feishu.py:131-131]().

Failure to route or deliver results in an `ERROR` log entry containing the `webhook_key` to assist in debugging configuration issues [sequoia_x/notify/feishu.py:132-135]().

**Sources:** [sequoia_x/notify/feishu.py:120-140]()

---

## Example Configuration

To route the "Turtle Trading" strategy to a specific bot and all others to a general bot, the `.env` file should be configured as follows:

```bash
# Fallback for all strategies
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/default_token

# Specific override for TurtleTradeStrategy (webhook_key = 'turtle')
STRATEGY_WEBHOOK_TURTLE=https://open.feishu.cn/open-apis/bot/v2/hook/turtle_specific_token
```

When `TurtleTradeStrategy` finishes, `main.py` calls `notifier.send(..., webhook_key="turtle")`. The `Settings` object resolves this to the `turtle_specific_token` URL. Any other strategy (e.g., `MaVolumeStrategy` with key `ma_volume`) will fallback to the `default_token` URL if `STRATEGY_WEBHOOK_MA_VOLUME` is not defined.

**Sources:** [.env.example:7-17](), [sequoia_x/core/config.py:59-71]()

---

# Page: Main Entrypoint and Orchestration

# Main Entrypoint and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



The `main.py` script serves as the central orchestrator for Sequoia-X V2. It manages the lifecycle of the application, from parsing command-line arguments and initializing infrastructure to executing data synchronization and strategy evaluation. The system is designed to run in two primary modes: **Backfill** (for historical data population) and **Daily** (for incremental updates and automated stock selection).

### CLI Argument Parsing and Configuration

The entrypoint uses `argparse` to determine the execution mode and performs global environment setup before initializing core components.

- **Global Timeout**: A global socket timeout of 10.0 seconds is set to prevent hanging during network operations with Baostock or Feishu APIs [main.py:15-16]().
- **Environment Variables**: `.env` files are loaded via `load_dotenv()` at the very beginning of the process [main.py:10-11]().
- **CLI Flag**: The `--backfill` flag toggles the system between the incremental daily pipeline and the historical data ingestion pipeline [main.py:33-38]().

| Step | Action | Code Entity |
| :--- | :--- | :--- |
| 1 | Load Environment | `dotenv.load_dotenv()` |
| 2 | Argument Parsing | `argparse.ArgumentParser` |
| 3 | Init Settings | `get_settings()` |
| 4 | Init Logger | `get_logger(__name__)` |
| 5 | Init Data Engine | `DataEngine(settings)` |

**Sources:** [main.py:10-50]()

---

### Initialization Sequence

The system follows a strict initialization order to ensure that logging and configuration are available before the `DataEngine` or `Strategies` are instantiated.

#### Orchestration Flow Diagram
The following diagram illustrates the transition from the CLI entrypoint to the specific operational modes.

```mermaid
graph TD
    subgraph "Entrypoint Space"
        START["main()"] --> PARSE["argparse.parse_args()"]
        PARSE --> SETTINGS["get_settings()"]
        SETTINGS --> LOGGER["get_logger()"]
        LOGGER --> ENGINE["DataEngine(settings)"]
    end

    subgraph "Logic Space"
        ENGINE --> MODE_CHECK{"is --backfill?"}
        MODE_CHECK -- "Yes" --> BACKFILL["engine.backfill()"]
        MODE_CHECK -- "No" --> DAILY["engine.sync_today_bulk()"]
        DAILY --> STRAT_LOOP["Strategy Loop"]
    end

    subgraph "Output Space"
        STRAT_LOOP --> NOTIFY["FeishuNotifier.send()"]
        BACKFILL --> EXIT["sys.exit(0)"]
        NOTIFY --> EXIT
    end
```
**Sources:** [main.py:31-74]()

---

### Backfill Mode Pipeline

Backfill mode is intended for initial setup or repairing gaps in the local SQLite database.

1. **Symbol Retrieval**: The engine fetches a complete list of all A-share symbols from Baostock [main.py:54]().
2. **Sequential Processing**: Unlike the daily mode, backfill uses a more conservative single-threaded approach (internally managed by `DataEngine`) to pull years of historical K-line data [main.py:52-55]().
3. **Completion**: Once the data is persisted to `sequoia_v2.db`, the program terminates without running strategies [main.py:56-57]().

**Sources:** [main.py:51-57](), [README.md:64-68]()

---

### Daily Mode Pipeline

Daily mode is the standard operational path, typically executed after market close. It coordinates data synchronization, strategy execution, and multi-channel notification.

#### 1. Data Synchronization
The system calls `engine.sync_today_bulk()`, which performs an incremental update. It identifies the delta between the last stored date in the database and the current date, fetching missing records in parallel (8 processes) [main.py:61-62](), [README.md:20]().

#### 2. Strategy Orchestration
A list of `BaseStrategy` implementations is instantiated. New strategies are added to the system by appending them to this list [main.py:64-72]().

| Strategy Class | Purpose |
| :--- | :--- |
| `MaVolumeStrategy` | Moving average and volume surge detection |
| `TurtleTradeStrategy` | 20-day breakout logic |
| `HighTightFlagStrategy` | Momentum and consolidation patterns |
| `LimitUpShakeoutStrategy` | Post-limit-up price action |
| `UptrendLimitDownStrategy` | Reversal patterns in uptrends |
| `RpsBreakoutStrategy` | Relative Price Strength breakouts |

#### 3. Notification Routing
For each strategy, the system:
- Executes `strategy.run()` to get a list of selected stock symbols [main.py:81]().
- Checks if the list is non-empty [main.py:84]().
- Dispatches the results via `FeishuNotifier.send()`, using the `webhook_key` defined in the strategy class to route the message to the correct Feishu bot [main.py:85-89]().

**Sources:** [main.py:59-92]()

---

### Error Handling and Exit Codes

The main loop is wrapped in a comprehensive `try...except` block to ensure that failures are logged before the process exits.

- **Logging Failures**: If an exception occurs, the system attempts to log the traceback using the configured `rich` logger [main.py:93-96]().
- **Fallback Logging**: If the logger itself fails (e.g., disk full), it falls back to standard `traceback.print_exc()` [main.py:97-99]().
- **Exit Status**: Any unhandled exception results in a `sys.exit(1)`, allowing external schedulers (like crontab) to detect failure [main.py:100]().

**Sources:** [main.py:93-100]()

---

### Scheduling Guidance

For production use, Sequoia-X is designed to be triggered via `cron`. It is recommended to run the script after 19:00 (7 PM) UTC+8 to ensure Baostock has finalized the daily post-adjustment (hfq) data.

**Example Crontab Configuration:**
```cron
15 19 * * 1-5 cd /root/Sequoia-X && .venv/bin/python main.py >> log.txt 2>&1
```
This schedule runs every weekday at 19:15, changes to the project directory, and executes the daily pipeline using the virtual environment's Python interpreter [README.md:78-80]().

**Sources:** [README.md:76-80]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_data_engine.py](tests/test_data_engine.py)
- [uv.lock](uv.lock)

</details>



The Sequoia-X V2 testing suite is designed to ensure the reliability of quantitative data processing and strategy execution through a combination of **property-based testing** and **behavioral mocking**. The project leverages `pytest` as the primary test runner, `Hypothesis` for generating edge-case data, and `pytest-mock` for isolating components during integration tests.

The testing infrastructure is defined in the `[project.optional-dependencies]` section of `pyproject.toml` [pyproject.toml:14-19]().

### Testing Philosophy

The codebase prioritizes high-confidence verification of data integrity and contract adherence:
1.  **Property-Based Testing**: Using `Hypothesis` to verify that system invariants (e.g., database uniqueness, strategy return types) hold true across a wide range of automatically generated inputs [tests/test_data_engine.py:28-33]().
2.  **Mocking**: External dependencies such as `baostock` and Feishu HTTP endpoints are mocked to ensure tests are deterministic and do not require network access.
3.  **Idempotency**: Tests verify that critical operations, such as logger initialization and database insertions, do not cause side effects when executed multiple times [tests/test_data_engine.py:33-53]().

### Test Suite Structure

The `tests/` directory contains modules corresponding to the core layers of the application:

| Test Module | Coverage Area | Key Techniques |
| :--- | :--- | :--- |
| `test_config.py` | Environment variable overrides and Pydantic validation. | `pytest.raises`, monkeypatch. |
| `test_data_engine.py` | SQLite schema integrity and `DataEngine` initialization. | `Hypothesis`, `tempfile`. |
| `test_strategy.py` | Strategy `run()` output contracts and indicator logic. | `pytest-mock`, `Hypothesis`. |
| `test_feishu.py` | Card construction and webhook routing. | Mocked requests, string matching. |
| `test_logger.py` | Singleton behavior of the `RichHandler` setup. | Handler counting. |
| `test_main.py` | Orchestration logic and error exit codes. | `sys.exit` interception. |

### Component Interaction Map

The following diagram illustrates how the testing utilities interact with the system components to verify the flow from configuration to notification.

**Test Orchestration Flow**
```mermaid
graph TD
    subgraph "Test Space"
        H["Hypothesis Strategies"]
        M["pytest-mock (mocker)"]
        T["Temporary Directory (tempfile)"]
    end

    subgraph "Code Entity Space"
        S["Settings (core/config.py)"]
        DE["DataEngine (data/engine.py)"]
        BS["BaseStrategy (strategy/base.py)"]
        FN["FeishuNotifier (notify/feishu.py)"]
    end

    H -- "Generates (symbol, date)" --> DE
    T -- "Isolates test.db" --> DE
    M -- "Mocks HTTP Post" --> FN
    M -- "Mocks get_ohlcv()" --> BS
    S -- "Injects Config" --> DE
    S -- "Injects Config" --> BS
```
Sources: [tests/test_data_engine.py:16-24](), [tests/test_data_engine.py:28-33](), [pyproject.toml:14-19]().

### Data Layer Verification

The system ensures data integrity at the database level. A critical test case verifies the `UNIQUE` constraint on the `(symbol, date)` composite key within the `stock_daily` table. This prevents duplicate records during incremental updates or overlapping backfills.

**Data Integrity Verification**
```mermaid
graph LR
    subgraph "Natural Language Space"
        V["Verify No Duplicates"]
    end

    subgraph "Code Entity Space"
        DE["DataEngine"]
        SD["stock_daily table"]
        IE["sqlite3.IntegrityError"]
    end

    V --> DE
    DE -- "executes" --> SD
    SD -- "throws on duplicate" --> IE
```
Sources: [tests/test_data_engine.py:33-53]().

### Detailed Test Documentation

For deep dives into specific testing implementations, refer to the following child pages:

*   **[Data Engine and Configuration Tests](#7.1)**: Detailed coverage of `tests/test_data_engine.py` and `tests/test_config.py`. Explains how `make_engine_in` [tests/test_data_engine.py:16-24]() creates isolated environments and how Pydantic handles missing fields.
*   **[Strategy, Notification, and Main Tests](#7.2)**: Detailed coverage of application-layer testing, including strategy output validation, Feishu card rendering, and the orchestration logic in `main.py`.

Sources: [pyproject.toml:26-28](), [tests/test_data_engine.py:1-14]().

---

# Page: Data Engine and Configuration Tests

# Data Engine and Configuration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_config.py](tests/test_config.py)
- [tests/test_data_engine.py](tests/test_data_engine.py)
- [uv.lock](uv.lock)

</details>



This page documents the testing infrastructure for the core data and configuration layers of Sequoia-X. The project utilizes **property-based testing** via `Hypothesis` alongside `pytest` to verify system invariants, such as database constraints and configuration validation.

## Configuration Tests

The configuration tests in `tests/test_config.py` verify that the `Settings` class (built on `pydantic-settings`) correctly handles environment variable overrides and enforces required fields.

### Environment Override Verification
The system ensures that any valid path provided via the `DB_PATH` environment variable correctly overrides the default configuration. This is tested using a `Hypothesis` strategy that generates diverse string patterns for file paths.

*   **Mechanism**: The test uses `monkeypatch` to set environment variables and clears the internal `_settings` singleton to ensure a fresh instantiation of `Settings` [tests/test_config.py:13-21]().
*   **Property**: For any generated `db_path`, `Settings().db_path` must equal the input value [tests/test_config.py:21-21]().

### Validation Constraints
The `Settings` class requires specific fields to be present (e.g., `feishu_webhook_url`). The test suite verifies that omitting these fields results in a `pydantic.ValidationError` [tests/test_config.py:25-34]().

**Configuration Validation Flow**

| Test Case | Input State | Expected Outcome |
| :--- | :--- | :--- |
| **Env Override** | `os.environ["DB_PATH"] = "test.db"` | `Settings.db_path == "test.db"` |
| **Missing Required** | `FEISHU_WEBHOOK_URL` unset | `ValidationError` raised |

**Sources**: [tests/test_config.py:1-38](), [sequoia_x/core/config.py:10-44]()

## Data Engine Tests

The data engine tests in `tests/test_data_engine.py` focus on the integrity of the SQLite storage layer and the behavior of the `DataEngine` class when interacting with the filesystem.

### The `make_engine_in()` Helper
To ensure test isolation, a helper function `make_engine_in()` is used to create a `DataEngine` instance pointing to a temporary directory.

*   **Implementation**: It accepts a `tmp_dir` path, constructs a temporary `test.db` path, and initializes a `Settings` object with this path before returning the `DataEngine` [tests/test_data_engine.py:16-24]().

### Property-Based Unique Constraint Verification
A critical invariant of the system is that the `stock_daily` table must not contain duplicate records for the same stock symbol on the same date. This is enforced by a `UNIQUE(symbol, date)` constraint in the schema.

*   **Strategy**: The test uses `st.text()` to generate 6-digit numeric symbols and `st.dates()` to generate trade dates [tests/test_data_engine.py:28-31]().
*   **Execution**:
    1.  A record is inserted into a temporary database.
    2.  An identical record is attempted to be inserted a second time.
    3.  The test catches the `sqlite3.IntegrityError` [tests/test_data_engine.py:45-48]().
    4.  The test verifies that the count for that `(symbol, date)` pair remains exactly `1` [tests/test_data_engine.py:49-53]().

### Code Entity Association: Data Engine Testing

The following diagram bridges the test logic to the internal `DataEngine` components.

**Data Engine Constraint Test Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Ensure no duplicate stock data"]
        B["Use random test data"]
    end

    subgraph "Code Entity Space"
        C["test_unique_symbol_date_constraint"]
        D["hypothesis.strategies (st.text, st.dates)"]
        E["make_engine_in()"]
        F["DataEngine (sequoia_x/data/engine.py)"]
        G["stock_daily (SQLite Table)"]
        H["sqlite3.IntegrityError"]
    end

    A --> C
    B --> D
    D --> C
    C --> E
    E --> F
    F -- "Initializes" --> G
    C -- "Double Insert" --> G
    G -- "Throws" --> H
    H -- "Caught by" --> C
```

**Sources**: [tests/test_data_engine.py:16-54](), [sequoia_x/data/engine.py:16-45]()

## Testing Infrastructure Summary

The testing suite relies on the following key dependencies and patterns:

| Component | Tool / Class | Purpose |
| :--- | :--- | :--- |
| **Test Runner** | `pytest` | Execution and fixture management. |
| **Property Engine** | `Hypothesis` | Generating edge-case inputs for symbols, dates, and paths. |
| **Mocking** | `monkeypatch` | Simulating environment variables for configuration tests. |
| **Isolation** | `tempfile.TemporaryDirectory` | Providing clean SQLite environments for each test iteration. |

### Configuration Mapping Diagram

This diagram maps the `Settings` class attributes to the test validation logic.

**Settings Validation Mapping**

```mermaid
graph LR
    subgraph "Environment Variables"
        ENV_DB["DB_PATH"]
        ENV_URL["FEISHU_WEBHOOK_URL"]
    end

    subgraph "Settings Class (sequoia_x/core/config.py)"
        S_DB["db_path: str"]
        S_URL["feishu_webhook_url: str"]
    end

    subgraph "Tests (tests/test_config.py)"
        T_OVER["test_env_overrides_default"]
        T_MISS["test_missing_required_field_raises"]
    end

    ENV_DB -- "Populates" --> S_DB
    ENV_URL -- "Populates" --> S_URL
    T_OVER -- "Verifies" --> S_DB
    T_MISS -- "Triggers ValidationError on" --> S_URL
```

**Sources**: [tests/test_config.py:10-38](), [sequoia_x/core/config.py:10-30]()

---

# Page: Strategy, Notification, and Main Tests

# Strategy, Notification, and Main Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_feishu.py](tests/test_feishu.py)
- [tests/test_logger.py](tests/test_logger.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



This page details the testing suite for the application layer of Sequoia-X V2, specifically covering strategy execution, Feishu notification delivery, logging idempotency, and the main entrypoint's error handling. These tests utilize **Hypothesis** for property-based testing and **unittest.mock** for isolating external dependencies like network calls and database state.

## Strategy Execution Tests

The strategy tests verify that any concrete implementation of `BaseStrategy` adheres to the expected interface contract, regardless of the underlying data provided by the `DataEngine`.

### Strategy Interface Verification
The test `test_strategy_run_returns_list_of_str` ensures that the `run()` method consistently returns a `list[str]` containing non-empty strings, which represents the list of selected stock symbols. This is critical for the notification layer, which expects this specific data structure.

*   **Mocking Pattern**: The `DataEngine` is instantiated with a temporary database, but its data-fetching methods (`get_all_symbols` and `get_ohlcv`) are patched to return controlled Hypothesis-generated data [tests/test_strategy.py:34-35]().
*   **Data Flow**:
    1.  Hypothesis generates a list of numeric strings (mock symbols) [tests/test_strategy.py:18-22]().
    2.  `DataEngine.get_all_symbols` is mocked to return this list [tests/test_strategy.py:34]().
    3.  `MaVolumeStrategy.run()` is called, which iterates through the symbols [tests/test_strategy.py:37]().
    4.  The result is validated to be a list of strings [tests/test_strategy.py:39-40]().

### Strategy Test Data Flow
| Component | Entity | Role in Test |
| :--- | :--- | :--- |
| **Input** | `st.lists` | Generates unique 6-digit numeric strings. |
| **Mock** | `engine.get_all_symbols` | Returns the generated list to simulate market symbols. |
| **Subject** | `MaVolumeStrategy` | The concrete strategy being exercised. |
| **Assertion** | `isinstance(result, list)` | Validates the return type contract. |

**Sources:** [tests/test_strategy.py:16-41]()

## Notification Layer Tests

The Feishu notification tests focus on the integrity of the JSON payload sent to the webhook and the robustness of the HTTP client.

### Payload and URL Routing
Two primary properties are verified for the `FeishuNotifier`:
1.  **Symbol Inclusion**: The `send()` method must include every selected symbol within the interactive card body [tests/test_feishu.py:31-44]().
2.  **Webhook Routing**: The notifier must use the URL provided by the `Settings` object, ensuring that strategy-specific overrides or default URLs are respected [tests/test_feishu.py:52-62]().

### Error Handling and Logging
The `FeishuNotifier` is designed to be "fail-silent" regarding exceptions—it should not crash the main execution if a network error occurs. However, it must log an `ERROR` level message if the HTTP status code is non-200.

*   **Implementation**: The test uses a custom `_ListHandler` attached to the `sequoia_x.notify.feishu` logger to capture log records during a simulated 4xx or 5xx response [tests/test_feishu.py:76-85]().

### Notification Code-to-Test Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Verify all symbols in message"]
        N2["Check URL routing"]
        N3["Ensure error logging"]
    end

    subgraph "Code Entity Space"
        C1["test_notification_contains_all_symbols"]
        C2["test_notification_uses_config_url"]
        C3["test_http_failure_logs_error"]
        S1["FeishuNotifier.send()"]
        S2["requests.post"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    C1 --> S1
    C2 --> S1
    C3 --> S1
    S1 --> S2
```
**Sources:** [tests/test_feishu.py:23-94]()

## Logger Idempotency Tests

The logging system must ensure that calling `get_logger()` multiple times for the same module does not result in duplicate logs or multiple `RichHandler` attachments.

*   **Singleton Behavior**: `test_get_logger_same_instance` verifies that `logger1 is logger2` for any given name string [tests/test_logger.py:10-15]().
*   **Handler Integrity**: It specifically checks that the length of `logger.handlers` remains exactly 1, preventing the common "double logging" bug in Python logging configurations [tests/test_logger.py:17]().

**Sources:** [tests/test_logger.py:7-18]()

## Main Entrypoint Tests

The `main.py` test suite ensures that the top-level orchestration handles unhandled exceptions by exiting with a non-zero status code, which is vital for CI/CD pipelines and crontab monitoring.

### Exception Propagation
The test `test_main_exits_nonzero_on_exception` mocks `get_settings` to raise a `RuntimeError`. It then verifies that `main_module.main()` catches this (or allows it to propagate to a top-level handler) and ultimately triggers `sys.exit(1)` via `pytest.raises(SystemExit)` [tests/test_main.py:17-23]().

### Main Execution Flow and Mocking
```mermaid
graph LR
    subgraph "Execution Logic"
        M1["main.py:main()"]
        M2["get_settings()"]
        M3["sys.exit(1)"]
    end

    subgraph "Test Logic"
        T1["test_main_exits_nonzero_on_exception"]
        T2["patch.object(main_module, 'get_settings')"]
        T3["pytest.raises(SystemExit)"]
    end

    T2 -- "Injects Error" --> M2
    M2 -- "Raises RuntimeError" --> M1
    M1 -- "Catch & Exit" --> M3
    M3 -- "Intercepted by" --> T3
```
**Sources:** [tests/test_main.py:14-23]()

## Summary of Hypothesis Strategies Used

The suite employs various `hypothesis.strategies` to ensure edge-case coverage:

| Strategy | Usage | Purpose |
| :--- | :--- | :--- |
| `st.lists(st.text(...))` | `test_strategy_run_returns_list_of_str` | Generates varied lengths of symbol lists. |
| `st.from_regex(...)` | `test_notification_uses_config_url` | Generates valid-looking Feishu webhook URLs. |
| `st.integers(400, 599)` | `test_http_failure_logs_error` | Tests all possible HTTP error codes. |
| `st.characters(...)` | `test_get_logger_same_instance` | Tests logger names with alphanumeric and special characters. |

**Sources:** [tests/test_feishu.py:24-29](), [tests/test_feishu.py:48-50](), [tests/test_feishu.py:66](), [tests/test_logger.py:8]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [sequoia_x/core/config.py](sequoia_x/core/config.py)
- [sequoia_x/data/engine.py](sequoia_x/data/engine.py)
- [sequoia_x/notify/feishu.py](sequoia_x/notify/feishu.py)
- [sequoia_x/strategy/rps_breakout.py](sequoia_x/strategy/rps_breakout.py)
- [sequoia_x/strategy/turtle_trade.py](sequoia_x/strategy/turtle_trade.py)

</details>



This page provides definitions for codebase-specific terminology, technical jargon, and Chinese market concepts used within Sequoia-X V2. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the system.

## System Terms and Abbreviations

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Backfill** | The process of performing a one-time bulk download of historical K-line data for all A-share symbols. | `DataEngine.backfill()` |
| **HFQ (后复权)** | "Post-reinstatement" adjustment. It keeps historical prices constant and adjusts current prices upward to account for dividends/splits. Used to ensure data consistency during incremental updates. | `_bs_fetch_batch` |
| **Incremental Update** | The daily process of fetching only the missing data since the last recorded date in the database. | `DataEngine.sync_today_bulk()` |
| **Webhook Routing** | The mechanism of directing strategy alerts to specific Feishu bots based on a `webhook_key`. | `Settings.get_webhook_url()` |
| **Vectorized Calculation** | Using `pandas` operations on entire columns instead of row-based loops to improve performance. | `TurtleTradeStrategy.run()` |

### Data Flow and Code Entity Mapping

The following diagram bridges the conceptual "Natural Language" tasks to the specific "Code Entities" that execute them.

**Diagram: Operational Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Download history for all stocks'"]
        B["'Update data for today'"]
        C["'Run strategy logic'"]
        D["'Notify the team'"]
    end

    subgraph "Code Entity Space"
        A1["DataEngine.backfill()"]
        B1["DataEngine.sync_today_bulk()"]
        C1["BaseStrategy.run()"]
        D1["FeishuNotifier.send()"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1

    A1 -->|"Writes to"| DB[("sqlite3: stock_daily")]
    B1 -->|"Uses"| MP["multiprocessing.Pool"]
    C1 -->|"Reads from"| DB
    D1 -->|"Fetches names via"| BS["baostock: query_stock_basic"]
```
Sources: [sequoia_x/data/engine.py:56-156](), [sequoia_x/strategy/base.py:1-20](), [sequoia_x/notify/feishu.py:14-141]()

---

## Market Concepts

### Reinstatement (复权)
In the A-share market, stock prices drop significantly during dividend payouts or stock splits (Ex-rights/Ex-dividends). To maintain a continuous price series for technical analysis, the system uses **HFQ (Post-reinstatement)**. This ensures that a "breakout" is a true price movement rather than a gap caused by corporate actions.
*   **Implementation**: Baostock is queried with `adjustflag="1"` [sequoia_x/data/engine.py:46-46]().

### Symbol Formatting
The codebase handles three different symbol formats depending on the context:
1.  **Pure Numeric**: e.g., `600519`. Used as the primary key in the local SQLite database [sequoia_x/data/engine.py:17-17]().
2.  **Baostock Format**: e.g., `sh.600519`. Required for API calls to Baostock. Prefixes are determined by the leading digit: `6` or `9` for `sh`, others for `sz` [sequoia_x/data/engine.py:90-93]().
3.  **Xueqiu (Snowball) Format**: e.g., `SH600519`. Used to generate clickable URLs in Feishu notifications [sequoia_x/notify/feishu.py:32-38]().

**Diagram: Symbol Transformation Logic**
```mermaid
graph LR
    Input["'600519' (Pure Numeric)"]
    
    subgraph "sequoia_x/data/engine.py"
        BS_FUNC["_to_baostock_code()"]
    end
    
    subgraph "sequoia_x/notify/feishu.py"
        XQ_FUNC["_to_xueqiu_code()"]
    end

    Input --> BS_FUNC
    Input --> XQ_FUNC
    
    BS_FUNC -->|"Returns"| Out1["'sh.600519'"]
    XQ_FUNC -->|"Returns"| Out2["'SH600519'"]
```
Sources: [sequoia_x/data/engine.py:90-93](), [sequoia_x/notify/feishu.py:32-38]()

---

## Technical Jargon

### RPS (Relative Price Strength)
A momentum indicator popularized by William O'Neil. It ranks a stock's price performance against the entire market over a specific period (usually 120 or 250 days).
*   **Implementation**: Calculated in `RpsBreakoutStrategy` using `rank(pct=True) * 100` [sequoia_x/strategy/rps_breakout.py:39-39]().

### Turtle Trade (海龟交易)
A classic trend-following strategy. In Sequoia-X, it is modified for the A-share market with additional filters:
*   **Breakout**: Price exceeds the 20-day high [sequoia_x/strategy/turtle_trade.py:49-49]().
*   **Liquidity Filter**: Daily turnover must exceed 100 million RMB [sequoia_x/strategy/turtle_trade.py:51-51]().
*   **Anti-Trap (防诱多)**: The candle must be a "Yang" line (close > open) and the price must be higher than the previous day's close [sequoia_x/strategy/turtle_trade.py:54-55]().

### Pydantic Settings
The system uses `pydantic-settings` for centralized configuration. It supports environment variable overrides and `.env` files.
*   **Dynamic Webhooks**: The system scans for environment variables prefixed with `STRATEGY_WEBHOOK_` to dynamically populate the `strategy_webhooks` dictionary [sequoia_x/core/config.py:28-33]().

### Multiprocessing Workers
To overcome the slow serial performance of Baostock API calls, the `DataEngine` uses a `multiprocessing.Pool`.
*   **Worker**: `_bs_fetch_batch` is a standalone function that performs `bs.login()` and `bs.logout()` within each process to ensure thread safety and connection stability [sequoia_x/data/engine.py:34-53]().

---

## Database Schema

The system uses a single table `stock_daily` within SQLite.

| Column | Type | Description |
|:---|:---|:---|
| `symbol` | TEXT | Pure numeric stock code. |
| `date` | TEXT | ISO format date (YYYY-MM-DD). |
| `open/high/low/close` | REAL | HFQ adjusted prices. |
| `volume` | REAL | Trading volume (shares). |
| `turnover` | REAL | Trading amount (RMB). |

**Constraint**: A unique index exists on `(symbol, date)` to prevent duplicate entries during incremental syncs [sequoia_x/data/engine.py:25-25]().

Sources: [sequoia_x/data/engine.py:14-31](), [sequoia_x/core/config.py:6-71](), [sequoia_x/strategy/turtle_trade.py:11-70](), [sequoia_x/strategy/rps_breakout.py:9-56]()