<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · extra page Visualization · fetched 2026-12-07 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/utils/book_rendering.py](market_gym/utils/book_rendering.py)

</details>



This document covers the real-time visualization system provided by the `book_rendering` module within the market_gym utilities package. The visualization system renders live order book data and agent performance metrics during trading simulations, enabling real-time monitoring of market conditions and agent behavior.

For information about other utility modules, see [Brazilian Market Utilities](#3.4.2). For details about the overall market_gym framework that this visualization system supports, see [Core Classes](#3.1).

## Visualization Architecture

The visualization system is built around matplotlib and provides a dynamic dashboard for monitoring trading simulations in real-time.

```mermaid
graph TB
    subgraph "Visualization System"
        INIT["img_init()"]
        UPDATE["img_update()"]
        STYLES["Text Styles"]
    end
    
    subgraph "Display Components"
        TIME["Time Display"]
        SUMMARY["Agent Summary Panel"]
        BOOKS["Order Book Panels"]
    end
    
    subgraph "Data Sources"
        ENV["Environment (e)"]
        AGENT["Agent (a)"]
        MATCHING["order_matching"]
        BOOK_DATA["Order Book Data"]
    end
    
    subgraph "Matplotlib Framework"
        FIG["Figure"]
        SUBPLOTS["subplot2grid()"]
        TEXT_OBJECTS["Text Objects"]
        AXES["Axes"]
    end
    
    INIT --> TIME
    INIT --> SUMMARY  
    INIT --> BOOKS
    
    UPDATE --> TIME
    UPDATE --> SUMMARY
    UPDATE --> BOOKS
    
    ENV --> INIT
    ENV --> UPDATE
    AGENT --> UPDATE
    
    MATCHING --> TIME
    BOOK_DATA --> BOOKS
    
    INIT --> FIG
    UPDATE --> TEXT_OBJECTS
    
    STYLES --> TEXT_OBJECTS
```

Sources: [market_gym/utils/book_rendering.py:1-174]()

## Real-time Update Flow

The visualization system follows a two-phase approach: initialization and continuous updates during simulation.

```mermaid
sequenceDiagram
    participant SIM as "Simulator"
    participant ENV as "Environment (e)"
    participant AGENT as "Agent (a)"
    participant VIZ as "book_rendering"
    participant PLT as "matplotlib"
    
    SIM->>PLT: Create figure
    SIM->>VIZ: img_init(fig, e)
    VIZ->>ENV: get_order_book() for each instrument
    VIZ->>PLT: Create subplot2grid layout
    VIZ->>PLT: Initialize text objects
    VIZ-->>SIM: Return d_obj (display objects)
    
    loop "Simulation Steps"
        SIM->>ENV: step()
        ENV->>AGENT: Market update
        SIM->>VIZ: img_update(d_obj, e, a)
        VIZ->>ENV: get_order_book() current data
        VIZ->>AGENT: Read performance metrics
        VIZ->>PLT: Update text content
        VIZ->>PLT: Highlight agent orders
        PLT->>SIM: Refresh display
    end
```

Sources: [market_gym/utils/book_rendering.py:28-116](), [market_gym/utils/book_rendering.py:119-174]()

## Key Components

### Initialization Function

The `img_init()` function sets up the visualization layout and creates the initial display structure:

| Component | Function | Location |
|-----------|----------|----------|
| Time Display | Shows current simulation time | Top center panel |
| Agent Summary | PnL, position, and trading metrics | Top right panel |
| Order Books | Live order book data for each instrument | Grid layout below |

The function dynamically calculates the grid layout based on the number of instruments being traded, using `subplot2grid()` to create a responsive dashboard layout.

**Key Parameters:**
- `fig`: matplotlib figure object
- `e`: Environment instance containing market data
- Returns: `d_obj` dictionary containing all display objects for updates

Sources: [market_gym/utils/book_rendering.py:28-116]()

### Update Function

The `img_update()` function refreshes the display with current market and agent data:

```mermaid
graph LR
    subgraph "Agent Data Extraction"
        PNL["agent_states[a]['Pnl']"]
        POS["agent_states[a][s_main_intrument]['Position']"]
        TRADES["qAsk + qBid totals"]
        DELTA["a.f_delta_pnl"]
        ORDERS["a.d_order_tree prices"]
    end
    
    subgraph "Market Data Extraction"
        TIME_DATA["e.order_matching.s_time"]
        BOOK_DATA["e.get_order_book() for each instrument"]
        MAIN_INSTR["e.s_main_intrument"]
    end
    
    subgraph "Display Updates"
        TIME_UPDATE["Update time display"]
        SUMMARY_UPDATE["Update PnL and position"]
        BOOK_UPDATE["Update order book displays"]
        HIGHLIGHT["Highlight agent orders"]
    end
    
    PNL --> SUMMARY_UPDATE
    POS --> SUMMARY_UPDATE
    TRADES --> SUMMARY_UPDATE
    DELTA --> SUMMARY_UPDATE
    
    TIME_DATA --> TIME_UPDATE
    BOOK_DATA --> BOOK_UPDATE
    ORDERS --> HIGHLIGHT
    MAIN_INSTR --> HIGHLIGHT
```

Sources: [market_gym/utils/book_rendering.py:119-174]()

### Text Styling System

The module defines several text style dictionaries for consistent formatting:

- `text_style`: Standard text formatting for order book data
- `header_style`: Bold formatting for column headers
- `time_style`: Large, centered formatting for time display
- `info_style`: Left-aligned formatting for agent metrics

Sources: [market_gym/utils/book_rendering.py:14-26]()

## Integration with Environment and Agent

### Environment Integration

The visualization system integrates with the Environment class through several key methods:

- `e.l_instrument`: List of trading instruments to display
- `e.get_order_book(s_cmm, True)`: Retrieves current order book data
- `e.order_matching.s_time`: Current simulation time
- `e.s_main_intrument`: Primary trading instrument identifier
- `e.agent_states[a]`: Agent performance data stored in environment

### Agent Integration

Agent-specific data is accessed for performance monitoring:

- `a.f_delta_pnl`: Current position PnL
- `a.d_order_tree[instrument]['ASK/BID'].keys()`: Agent's active order prices

The system highlights agent orders in the order book display by applying gray background styling to prices where the agent has active orders.

Sources: [market_gym/utils/book_rendering.py:122-140](), [market_gym/utils/book_rendering.py:155-169]()

## Display Layout and Metrics

### Order Book Display Format

Each order book panel shows a standardized 5-level view:

| Column | Content | Format |
|--------|---------|--------|
| qBid | Bid quantities | `{:0,.0f}` (comma-separated integers) |
| Bid | Bid prices | `{:0.02f}` (2 decimal places) |
| Ask | Ask prices | `{:0.02f}` (2 decimal places) |
| qAsk | Ask quantities | `{:0,.0f}` (comma-separated integers) |

### Agent Summary Metrics

The summary panel displays:

- **PnL**: Total profit and loss in Brazilian Reais (`R$ {:.01f}`)
- **Position**: Current position on main instrument (`{:.0f}`)
- **PnL on Position**: Position-specific PnL (`{:.01f}`)
- **Total Traded**: Sum of bid and ask quantities (`{:.0f}`)

### Visual Indicators

Agent orders are highlighted with gray background (`facecolor='gray', alpha=0.5`) to distinguish them from market orders, providing immediate visual feedback on agent placement in the order book.

Sources: [market_gym/utils/book_rendering.py:81-86](), [market_gym/utils/book_rendering.py:96-111](), [market_gym/utils/book_rendering.py:141-144](), [market_gym/utils/book_rendering.py:155-169]()

---

