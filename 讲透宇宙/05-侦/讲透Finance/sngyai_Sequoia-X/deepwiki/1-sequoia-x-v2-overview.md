<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 1 Sequoia-X V2 Overview · fetched 2026-11-12 -->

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

