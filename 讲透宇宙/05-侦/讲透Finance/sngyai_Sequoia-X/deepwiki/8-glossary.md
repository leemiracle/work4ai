<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 8 Glossary · fetched 2026-11-12 -->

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