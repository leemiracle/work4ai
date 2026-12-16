<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 6 Main Entrypoint and Orchestration · fetched 2026-11-12 -->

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

