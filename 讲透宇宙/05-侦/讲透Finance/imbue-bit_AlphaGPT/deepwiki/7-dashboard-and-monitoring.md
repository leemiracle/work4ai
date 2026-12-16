<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 7 Dashboard and Monitoring · fetched 2026-11-12 -->

# Dashboard and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dashboard/app.py](dashboard/app.py)
- [dashboard/data_service.py](dashboard/data_service.py)
- [dashboard/visualizer.py](dashboard/visualizer.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)

</details>



This document describes the Streamlit-based monitoring dashboard that provides real-time visibility into the AlphaGPT trading system. The dashboard aggregates data from multiple sources (PostgreSQL, Solana RPC, local JSON files, and log files) to display portfolio positions, market opportunities, wallet status, and system logs. It also provides emergency stop functionality to halt trading operations.

For information about the production execution system that the dashboard monitors, see [Production Execution System](#6). For details on data sources, see [Data Pipeline](#3).

## System Purpose and Architecture

The monitoring layer serves three primary functions:

1. **Real-time Portfolio Monitoring**: Display active positions, unrealized PnL, entry/exit prices, and moonbag tracking
2. **Market Intelligence**: Show top trading opportunities from the database with liquidity, volume, and FDV metrics
3. **Operational Control**: Provide wallet balance visibility, system log monitoring, and emergency stop capability

The dashboard is a read-only interface with one critical write operation: creating a `STOP_SIGNAL` file that triggers graceful shutdown of the trading bot.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Data Sources"
        PG[(PostgreSQL<br/>ohlcv + tokens)]
        JSON1[portfolio_state.json]
        JSON2[best_meme_strategy.json]
        LOGS[strategy.log]
        RPC[Solana RPC<br/>QuickNode]
    end
    
    subgraph "Service Layer"
        DS[DashboardService<br/>data_service.py]
        DS_INIT["__init__()<br/>Initialize DB + RPC"]
        DS_PORT["load_portfolio()<br/>Parse JSON"]
        DS_MKT["get_market_overview()<br/>SQL Query"]
        DS_BAL["get_wallet_balance()<br/>RPC Call"]
        DS_LOGS["get_recent_logs()<br/>File I/O"]
        
        DS --> DS_INIT
        DS --> DS_PORT
        DS --> DS_MKT
        DS --> DS_BAL
        DS --> DS_LOGS
    end
    
    subgraph "Visualization Layer"
        VIZ[visualizer.py]
        PLOT_PNL["plot_pnl_distribution()<br/>Plotly Bar Chart"]
        PLOT_MKT["plot_market_scatter()<br/>Plotly Scatter"]
        
        VIZ --> PLOT_PNL
        VIZ --> PLOT_MKT
    end
    
    subgraph "Streamlit UI"
        APP[app.py<br/>Main Application]
        SIDEBAR[Sidebar<br/>Wallet + Controls]
        METRICS[Metrics Row<br/>4 Columns]
        TAB1[Portfolio Tab<br/>Positions + Chart]
        TAB2[Market Scanner Tab<br/>DB Snapshot]
        TAB3[Logs Tab<br/>Tail 20 Lines]
        REFRESH[Auto-Refresh<br/>30s Loop]
        ESTOP[Emergency Stop Button<br/>Write STOP_SIGNAL]
        
        APP --> SIDEBAR
        APP --> METRICS
        APP --> TAB1
        APP --> TAB2
        APP --> TAB3
        APP --> REFRESH
        SIDEBAR --> ESTOP
    end
    
    PG --> DS_MKT
    JSON1 --> DS_PORT
    JSON2 --> DS
    LOGS --> DS_LOGS
    RPC --> DS_BAL
    
    DS_PORT --> TAB1
    DS_MKT --> TAB2
    DS_BAL --> SIDEBAR
    DS_LOGS --> TAB3
    
    DS_PORT --> PLOT_PNL
    DS_MKT --> PLOT_MKT
    
    PLOT_PNL --> TAB1
    PLOT_MKT --> TAB2
    
    ESTOP -.->|Creates File| STOP_FILE[STOP_SIGNAL]
```

**Sources**: [dashboard/app.py:1-111](), [dashboard/data_service.py:1-82](), [dashboard/visualizer.py:1-40]()

## DashboardService: Data Aggregation Layer

The `DashboardService` class in [dashboard/data_service.py:11-82]() is responsible for fetching and transforming data from all external sources. It is instantiated once via Streamlit's `@st.cache_resource` decorator to maintain persistent connections.

### Initialization and Configuration

```mermaid
graph LR
    ENV[.env File] --> LOAD[load_dotenv]
    LOAD --> DBCFG["DB_USER<br/>DB_PASSWORD<br/>DB_HOST<br/>DB_NAME"]
    LOAD --> RPCCFG["QUICKNODE_RPC_URL"]
    LOAD --> KEYCFG["SOLANA_PRIVATE_KEY"]
    
    DBCFG --> ENGINE["sqlalchemy.create_engine()<br/>PostgreSQL Connection"]
    RPCCFG --> RPC["Client(rpc_url)<br/>Solana RPC Client"]
    KEYCFG --> WALLET["_get_wallet_address()<br/>Parse Keypair"]
    
    ENGINE --> INIT["DashboardService.__init__()"]
    RPC --> INIT
    WALLET --> INIT
```

The initialization process [dashboard/data_service.py:12-20]():

| Configuration | Environment Variable | Default Value | Purpose |
|--------------|---------------------|---------------|---------|
| Database User | `DB_USER` | `postgres` | PostgreSQL authentication |
| Database Password | `DB_PASSWORD` | `password` | PostgreSQL authentication |
| Database Host | `DB_HOST` | `localhost` | PostgreSQL server address |
| Database Name | `DB_NAME` | `crypto_quant` | Target database schema |
| RPC Endpoint | `QUICKNODE_RPC_URL` | `https://api.mainnet-beta.solana.com` | Solana blockchain queries |
| Private Key | `SOLANA_PRIVATE_KEY` | Empty string | Wallet identity (JSON array or base58) |

**Sources**: [dashboard/data_service.py:12-20](), [requirements.txt:27]()

### Wallet Balance Retrieval

The `get_wallet_balance()` method [dashboard/data_service.py:34-39]() queries the Solana RPC endpoint for the wallet's SOL balance:

```mermaid
sequenceDiagram
    participant UI as "Streamlit UI"
    participant DS as "DashboardService"
    participant RPC as "Solana RPC Client"
    participant BC as "Solana Blockchain"
    
    UI->>DS: get_wallet_balance()
    DS->>DS: Parse wallet_addr from Pubkey
    DS->>RPC: get_balance(Pubkey)
    RPC->>BC: Query account balance
    BC-->>RPC: lamports value
    RPC-->>DS: resp.value (int)
    DS->>DS: Convert lamports to SOL (÷ 1e9)
    DS-->>UI: SOL balance (float)
```

The wallet address is derived from the private key in `_get_wallet_address()` [dashboard/data_service.py:22-32](), which supports two formats:
- **JSON array format**: `[1, 2, 3, ..., 64]` → parsed via `Keypair.from_bytes(json.loads(pk_str))`
- **Base58 string format**: `"5Ke8...xyz"` → parsed via `Keypair.from_base58_string(pk_str)`

**Sources**: [dashboard/data_service.py:22-39]()

### Portfolio State Loading

The `load_portfolio()` method [dashboard/data_service.py:41-53]() reads `portfolio_state.json` and calculates unrealized PnL:

```mermaid
graph TB
    FILE[portfolio_state.json] --> READ["json.load()"]
    READ --> CHECK{Empty Data?}
    CHECK -->|Yes| EMPTY["pd.DataFrame()"]
    CHECK -->|No| PARSE["pd.DataFrame(data.values())"]
    
    PARSE --> CALC["pnl_pct = (highest_price - entry_price) / entry_price"]
    CALC --> DF["DataFrame with:<br/>symbol, entry_price,<br/>highest_price, amount_held,<br/>pnl_pct, is_moonbag"]
    
    DF --> RETURN[Return DataFrame]
    EMPTY --> RETURN
```

The JSON file structure is a dictionary where keys are token addresses and values contain position metadata. The computed `pnl_pct` column represents percentage gain/loss from the initial entry price to the highest observed price (used for trailing stop calculations).

**Sources**: [dashboard/data_service.py:41-53]()

### Market Overview Query

The `get_market_overview()` method [dashboard/data_service.py:62-74]() executes a SQL query to retrieve the latest market snapshot:

```sql
SELECT t.symbol, o.address, o.close, o.volume, o.liquidity, o.fdv, o.time
FROM ohlcv o
JOIN tokens t ON o.address = t.address
WHERE o.time = (SELECT MAX(time) FROM ohlcv)
ORDER BY o.liquidity DESC
LIMIT 50
```

This query:
1. Joins the `ohlcv` (OHLCV timeseries data) and `tokens` (token metadata) tables
2. Filters to only the most recent timestamp using a subquery
3. Orders by liquidity descending to prioritize high-liquidity opportunities
4. Limits to top 50 tokens

**Sources**: [dashboard/data_service.py:62-74]()

### Log File Reading

The `get_recent_logs()` method [dashboard/data_service.py:76-82]() reads the tail of `strategy.log`:

```python
# Simplified logic from data_service.py:76-82
def get_recent_logs(self, n=50):
    log_file = "strategy.log"
    if not os.path.exists(log_file): 
        return []
    with open(log_file, "r") as f:
        lines = f.readlines()
        return lines[-n:]  # Return last n lines
```

This uses simple file I/O to avoid requiring complex log aggregation infrastructure. The default parameter `n=50` is overridden to `n=20` in the UI [dashboard/app.py:102]().

**Sources**: [dashboard/data_service.py:76-82]()

## Streamlit Application: User Interface

The main application in [dashboard/app.py:1-111]() orchestrates the UI layout using Streamlit's declarative API.

### Page Configuration and Styling

The application configures the Streamlit page [dashboard/app.py:7-12]():

```python
st.set_page_config(
    page_title="MemeAlpha Commander",
    page_icon="🐕",
    layout="wide",
    initial_sidebar_state="expanded"
)
```

Custom CSS is injected [dashboard/app.py:14-24]() to style metric cards with dark theme aesthetics.

**Sources**: [dashboard/app.py:7-24]()

### Service Initialization with Caching

The `DashboardService` is instantiated using Streamlit's resource caching [dashboard/app.py:26-30]():

```python
@st.cache_resource
def get_service():
    return DashboardService()

svc = get_service()
```

The `@st.cache_resource` decorator ensures the service is created only once across all user sessions and page reruns, maintaining persistent database and RPC connections.

**Sources**: [dashboard/app.py:26-30]()

### Sidebar: Wallet Status and Control Panel

```mermaid
graph TD
    SIDEBAR[Sidebar Component] --> TITLE["st.sidebar.title('MemeAlpha Bot')"]
    TITLE --> WALLET_SEC["st.subheader('Wallet Status')"]
    WALLET_SEC --> BAL_METRIC["st.metric('SOL Balance', f'{bal:.4f} SOL')"]
    
    BAL_METRIC --> CTRL_SEC["st.subheader('Control Panel')"]
    CTRL_SEC --> REFRESH_BTN["st.button('Refresh Data')"]
    CTRL_SEC --> ESTOP_BTN["st.button('EMERGENCY STOP', type='primary')"]
    
    REFRESH_BTN -->|Clicked| RERUN["st.rerun()"]
    ESTOP_BTN -->|Clicked| WRITE_FILE["Write 'STOP' to STOP_SIGNAL"]
    WRITE_FILE --> ERROR["st.error('STOP SIGNAL SENT...')"]
```

The sidebar implementation [dashboard/app.py:32-48]():

1. **Wallet Balance**: Calls `svc.get_wallet_balance()` and displays SOL balance with 4 decimal precision
2. **Refresh Button**: Triggers `st.rerun()` to reload all data
3. **Emergency Stop Button**: Creates a `STOP_SIGNAL` file that the trading bot monitors. When detected, the bot terminates gracefully before the next trade cycle.

**Sources**: [dashboard/app.py:32-48]()

### Top-Level Metrics Row

The metrics row [dashboard/app.py:50-70]() displays four key indicators using Streamlit's column layout:

| Column | Metric | Calculation | Data Source |
|--------|--------|-------------|-------------|
| 1 | Open Positions | `len(portfolio_df)` | `portfolio_state.json` |
| 2 | Total Invested | `sum(initial_cost_sol)` | `portfolio_state.json` |
| 3 | Unrealized PnL | `sum(amount_held × highest_price) - total_invested` | Computed from portfolio |
| 4 | Active Strategy | `"AlphaGPT-v1"` | `best_meme_strategy.json` |

The PnL calculation uses `highest_price` rather than current market price because the dashboard does not have real-time price feeds—it relies on the cached `portfolio_state.json` which is updated by the trading bot.

**Sources**: [dashboard/app.py:50-70]()

### Tab 1: Portfolio Positions

```mermaid
graph TB
    TAB1["tab1: Portfolio"] --> CHECK{portfolio_df.empty?}
    CHECK -->|No| DISPLAY[Display DataFrame]
    CHECK -->|Yes| INFO["st.info('No active positions')"]
    
    DISPLAY --> COLS["Select Columns:<br/>symbol, entry_price,<br/>highest_price, amount_held,<br/>pnl_pct, is_moonbag"]
    COLS --> FORMAT["Format pnl_pct as percentage<br/>Format entry_price with 6 decimals"]
    FORMAT --> TABLE["st.dataframe(show_df)"]
    
    TABLE --> CHART["plot_pnl_distribution(portfolio_df)"]
    CHART --> PLOTLY["st.plotly_chart(fig)"]
```

The portfolio tab [dashboard/app.py:74-90]():

1. Checks if `portfolio_df` is empty
2. If not empty:
   - Selects relevant columns for display
   - Formats `pnl_pct` as percentage string (`f"{x:.2%}"`)
   - Formats `entry_price` with 6 decimal places for meme token precision
   - Displays the DataFrame using `st.dataframe()` with full container width
   - Plots PnL distribution using `plot_pnl_distribution()` from the visualization layer
3. If empty, displays an informational message

**Sources**: [dashboard/app.py:74-90]()

### Tab 2: Market Scanner

The market scanner tab [dashboard/app.py:92-98]() displays opportunities from the database:

```python
with tab2:
    st.subheader("Top Opportunities (DB Snapshot)")
    if not market_df.empty:
        st.plotly_chart(plot_market_scatter(market_df), use_container_width=True)
        st.dataframe(market_df, use_container_width=True)
    else:
        st.warning("No market data found in DB. Is the Data Pipeline running?")
```

The scatter plot visualizes liquidity vs. volume with bubble size representing FDV (fully diluted valuation), helping identify tokens with strong market activity.

**Sources**: [dashboard/app.py:92-98]()

### Tab 3: System Logs

The logs tab [dashboard/app.py:100-106]() displays the most recent log entries:

```python
with tab3:
    st.subheader("System Logs (Tail 20)")
    logs = svc.get_recent_logs(20)
    if logs:
        st.code("".join(logs), language="text")
    else:
        st.caption("No logs found or log file path incorrect.")
```

Logs are rendered as code blocks with monospace font for readability. This is useful for debugging and monitoring bot activity.

**Sources**: [dashboard/app.py:100-106]()

### Auto-Refresh Mechanism

The auto-refresh feature [dashboard/app.py:108-111]() creates a self-reloading dashboard:

```python
time.sleep(1) 
if st.checkbox("Auto-Refresh (30s)", value=True):
    time.sleep(30)
    st.rerun()
```

When the checkbox is enabled (default state), the dashboard sleeps for 30 seconds and then calls `st.rerun()`, which triggers a full page reload. This creates a continuous monitoring loop without requiring manual refresh.

**Note**: The initial `time.sleep(1)` prevents excessive CPU usage from rapid rerun loops.

**Sources**: [dashboard/app.py:108-111]()

## Visualization Layer: Plotly Charts

The [dashboard/visualizer.py:1-40]() module provides two charting functions using Plotly.

### PnL Distribution Bar Chart

The `plot_pnl_distribution()` function [dashboard/visualizer.py:5-23]() creates a color-coded bar chart:

```mermaid
graph LR
    INPUT[portfolio_df] --> CHECK{Empty?}
    CHECK -->|Yes| EMPTY["go.Figure()"]
    CHECK -->|No| COLORS["Generate color list:<br/>Green if pnl_pct > 0<br/>Red if pnl_pct <= 0"]
    
    COLORS --> BAR["go.Bar(<br/>x=symbol,<br/>y=pnl_pct,<br/>marker_color=colors)"]
    BAR --> LAYOUT["Update layout:<br/>title, yaxis_tickformat,<br/>template='plotly_dark'"]
    
    LAYOUT --> RETURN[Return Figure]
    EMPTY --> RETURN
```

The color mapping logic [dashboard/visualizer.py:9]():
```python
colors = ['#00FF00' if x > 0 else '#FF0000' for x in portfolio_df['pnl_pct']]
```

This creates a visual distinction between profitable (green) and losing (red) positions at a glance.

**Sources**: [dashboard/visualizer.py:5-23]()

### Market Scatter Plot

The `plot_market_scatter()` function [dashboard/visualizer.py:25-40]() uses Plotly Express for a three-dimensional scatter visualization:

```python
fig = px.scatter(
    market_df,
    x="liquidity",
    y="volume",
    size="fdv",
    color="symbol",
    hover_name="symbol",
    log_x=True,
    log_y=True,
    title="Market Liquidity vs Volume (Bubble Size = FDV)",
    template="plotly_dark"
)
```

Key parameters:
- **x-axis**: Liquidity (log scale) — represents available trading depth
- **y-axis**: Volume (log scale) — represents trading activity
- **Bubble size**: FDV — represents token market cap at full dilution
- **Color**: Symbol — distinguishes different tokens
- **Log scales**: Accommodate wide value ranges typical in crypto markets

This visualization helps identify "sweet spot" tokens with high liquidity and volume, which are ideal trading targets.

**Sources**: [dashboard/visualizer.py:25-40]()

## Data Flow and Refresh Cycle

The complete data flow through the dashboard follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Streamlit as "Streamlit Runtime"
    participant DS as "DashboardService"
    participant PG as "PostgreSQL"
    participant FS as "File System"
    participant RPC as "Solana RPC"
    
    User->>Streamlit: Load Dashboard URL
    Streamlit->>DS: Initialize (cached)
    DS->>PG: Create SQLAlchemy engine
    DS->>RPC: Create Solana client
    DS-->>Streamlit: Service ready
    
    Streamlit->>DS: get_wallet_balance()
    DS->>RPC: Query SOL balance
    RPC-->>DS: Balance in lamports
    DS-->>Streamlit: Balance in SOL
    
    Streamlit->>DS: load_portfolio()
    DS->>FS: Read portfolio_state.json
    FS-->>DS: Raw JSON data
    DS->>DS: Calculate pnl_pct
    DS-->>Streamlit: Portfolio DataFrame
    
    Streamlit->>DS: get_market_overview()
    DS->>PG: Execute SQL query
    PG-->>DS: Market data rows
    DS-->>Streamlit: Market DataFrame
    
    Streamlit->>DS: load_strategy_info()
    DS->>FS: Read best_meme_strategy.json
    FS-->>DS: Strategy metadata
    DS-->>Streamlit: Strategy dict
    
    Streamlit->>DS: get_recent_logs(20)
    DS->>FS: Read strategy.log tail
    FS-->>DS: Last 20 lines
    DS-->>Streamlit: Log list
    
    Streamlit->>Streamlit: Render UI components
    Streamlit-->>User: Display dashboard
    
    Note over Streamlit: Wait 30 seconds
    Streamlit->>Streamlit: st.rerun()
    
    Note over Streamlit: Cycle repeats
```

**Sources**: [dashboard/app.py:1-111](), [dashboard/data_service.py:1-82]()

## Emergency Stop Mechanism

The emergency stop functionality provides a fail-safe to halt trading operations:

```mermaid
graph TB
    USER[User Clicks<br/>EMERGENCY STOP Button] --> WRITE["with open('STOP_SIGNAL', 'w')<br/>f.write('STOP')"]
    WRITE --> FILE[STOP_SIGNAL<br/>File Created]
    WRITE --> UI["st.error('STOP SIGNAL SENT...')"]
    
    FILE -.->|Detected by| BOT[Trading Bot Main Loop]
    BOT --> CHECK{File Exists?}
    CHECK -->|Yes| TERM[Graceful Termination]
    CHECK -->|No| CONT[Continue Trading]
    
    TERM --> CLEANUP[Close Positions<br/>Save State]
    CLEANUP --> EXIT[Exit Process]
```

Implementation details [dashboard/app.py:45-48]():

```python
if st.button("EMERGENCY STOP", type="primary"):
    with open("STOP_SIGNAL", "w") as f:
        f.write("STOP")
    st.error("STOP SIGNAL SENT, Process will terminate on next cycle.")
```

The trading bot (not shown in dashboard code) checks for the existence of this file before each trade cycle. When detected, it:
1. Stops accepting new signals
2. Closes any pending transactions
3. Persists final portfolio state
4. Exits cleanly

**Sources**: [dashboard/app.py:45-48]()

## Deployment and Configuration

### Environment Variables

The dashboard requires the following environment variables in a `.env` file:

| Variable | Required | Description |
|----------|----------|-------------|
| `DB_USER` | Yes | PostgreSQL username |
| `DB_PASSWORD` | Yes | PostgreSQL password |
| `DB_HOST` | Yes | PostgreSQL server address |
| `DB_NAME` | Yes | Database name (typically `crypto_quant`) |
| `QUICKNODE_RPC_URL` | Yes | Solana RPC endpoint URL |
| `SOLANA_PRIVATE_KEY` | Yes | Wallet private key (JSON array or base58) |

**Sources**: [dashboard/data_service.py:12-20]()

### Required Dependencies

The dashboard depends on the following packages from [requirements.txt:1-50]():

| Package | Version | Purpose |
|---------|---------|---------|
| `streamlit` | >=1.28.0 | Web framework |
| `plotly` | >=5.17.0 | Interactive charts |
| `pandas` | >=2.0.0 | DataFrame operations |
| `sqlalchemy` | >=2.0.0 | Database ORM |
| `solana` | >=0.30.0 | Solana RPC client |
| `solders` | >=0.18.0 | Solana Rust bindings |
| `python-dotenv` | >=1.0.0 | Environment configuration |

**Sources**: [requirements.txt:14-41]()

### Launch Command

To run the dashboard:

```bash
streamlit run dashboard/app.py
```

Default configuration:
- **Port**: 8501
- **Host**: localhost
- **Hot reload**: Enabled in development

For production deployment, use:

```bash
streamlit run dashboard/app.py --server.port=8501 --server.address=0.0.0.0
```

**Sources**: [dashboard/app.py:1-111]()

## File Dependencies Summary

The dashboard layer depends on these external files:

```mermaid
graph TB
    subgraph "Dashboard Components"
        APP[app.py]
        DS[data_service.py]
        VIZ[visualizer.py]
    end
    
    subgraph "Configuration"
        ENV[.env<br/>Environment Variables]
    end
    
    subgraph "Data Storage"
        PG[(PostgreSQL<br/>ohlcv + tokens tables)]
        JSON1[portfolio_state.json<br/>Current Positions]
        JSON2[best_meme_strategy.json<br/>Active Strategy]
        LOGS[strategy.log<br/>Bot Logs]
    end
    
    subgraph "Control Files"
        STOP[STOP_SIGNAL<br/>Emergency Stop Flag]
    end
    
    ENV --> DS
    
    DS --> PG
    DS --> JSON1
    DS --> JSON2
    DS --> LOGS
    
    APP --> DS
    APP --> VIZ
    APP -.->|Writes| STOP
    
    VIZ --> APP
```

**Read Operations**:
- PostgreSQL database via SQLAlchemy
- `portfolio_state.json` for position tracking
- `best_meme_strategy.json` for strategy metadata
- `strategy.log` for system logs
- Solana RPC for wallet balance

**Write Operations**:
- `STOP_SIGNAL` file creation (emergency stop only)

**Sources**: [dashboard/app.py:1-111](), [dashboard/data_service.py:1-82](), [dashboard/visualizer.py:1-40]()

---

