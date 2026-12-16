<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Strategy Agent and Runtime · fetched 2026-11-12 -->

# Strategy Agent and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/agents/common/trading/README.md](python/valuecell/agents/common/trading/README.md)
- [python/valuecell/agents/common/trading/_internal/coordinator.py](python/valuecell/agents/common/trading/_internal/coordinator.py)
- [python/valuecell/agents/common/trading/_internal/runtime.py](python/valuecell/agents/common/trading/_internal/runtime.py)
- [python/valuecell/agents/common/trading/_internal/stream_controller.py](python/valuecell/agents/common/trading/_internal/stream_controller.py)
- [python/valuecell/agents/common/trading/models.py](python/valuecell/agents/common/trading/models.py)
- [python/valuecell/agents/common/trading/portfolio/in_memory.py](python/valuecell/agents/common/trading/portfolio/in_memory.py)
- [python/valuecell/agents/common/trading/utils.py](python/valuecell/agents/common/trading/utils.py)
- [python/valuecell/server/api/routers/strategy_agent.py](python/valuecell/server/api/routers/strategy_agent.py)
- [python/valuecell/server/services/strategy_persistence.py](python/valuecell/server/services/strategy_persistence.py)

</details>



## Purpose and Scope

This document explains the **Strategy Runtime** architecture, the core orchestration layer that manages automated trading strategy execution in ValueCell. The runtime coordinates market data fetching, feature computation, decision-making, trade execution, and state persistence across a continuous decision cycle loop.

The runtime is implemented in [python/valuecell/agents/common/trading/_internal/]() and provides a compositional architecture where specialized components can be customized or replaced. This page covers:

- **StrategyRuntime**: The main runtime object and initialization process
- **DecisionCoordinator**: The orchestrator that executes individual decision cycles
- **StreamController**: Lifecycle management and persistence coordination
- **Component Composition**: How portfolio service, features pipeline, composer, and execution gateway are wired together

For strategy persistence and data models, see [3.4.2 Strategy Service and API](). For exchange integration details, see [3.4.3 Exchange Integration](). For the agent wrapper and A2A protocol, see [3.2 Agent Framework]().

---

## Strategy Agent System Overview

Strategy agents orchestrate automated trading by executing a continuous cycle of market analysis, decision generation, trade execution, and portfolio monitoring. The system separates concerns across several key components:

```mermaid
graph TB
    subgraph "Strategy Agent Layer"
        PromptAgent["PromptBasedStrategyAgent<br/>(LLM-driven decisions)"]
        GridAgent["GridStrategyAgent<br/>(Algorithmic rules)"]
    end
    
    subgraph "Decision Generation"
        Composer["Decision Composer<br/>(generates TradeInstruction)"]
        Rationale["Rationale Generator<br/>(explains decisions)"]
    end
    
    subgraph "State Management"
        PortfolioMgr["Portfolio Manager<br/>(in-memory state)"]
        PositionTracker["Position Tracker<br/>(PositionSnapshot)"]
    end
    
    subgraph "Execution Engine"
        Executor["Trading Executor<br/>(CCXT integration)"]
        Guardrails["Risk Guardrails<br/>(position limits, leverage checks)"]
    end
    
    subgraph "Persistence Layer"
        PersistTrades["persist_trade_history()<br/>(TradeHistoryEntry)"]
        PersistPortfolio["persist_portfolio_view()<br/>(PortfolioView)"]
        PersistCycle["persist_compose_cycle()<br/>(compose_id, rationale)"]
        PersistInstr["persist_instructions()<br/>(TradeInstruction list)"]
    end
    
    subgraph "Data Store"
        StrategyRepo["StrategyRepository<br/>(strategies, holdings, details,<br/>cycles, instructions)"]
    end
    
    PromptAgent --> Composer
    GridAgent --> Composer
    
    Composer --> Rationale
    Composer --> PortfolioMgr
    
    PortfolioMgr --> PositionTracker
    PortfolioMgr --> Guardrails
    
    Guardrails --> Executor
    
    Executor --> PersistTrades
    PortfolioMgr --> PersistPortfolio
    Composer --> PersistCycle
    Composer --> PersistInstr
    
    PersistTrades --> StrategyRepo
    PersistPortfolio --> StrategyRepo
    PersistCycle --> StrategyRepo
    PersistInstr --> StrategyRepo
```

**Sources:** [python/valuecell/server/services/strategy_persistence.py:1-366]()

---

## Agent Types

### PromptBasedStrategyAgent

The `PromptBasedStrategyAgent` uses large language models to make trading decisions. It analyzes market data, portfolio state, and strategy configuration through LLM prompts to generate context-aware trading instructions.

**Key Characteristics:**
- **Dynamic decision-making**: Adapts to changing market conditions via LLM reasoning
- **Explainable trades**: Generates rationale for each decision cycle
- **Configurable behavior**: Strategy prompts stored in configuration templates
- **Market-aware**: Can incorporate news, technical indicators, and fundamental data

### GridStrategyAgent

The `GridStrategyAgent` implements algorithmic trading strategies using predefined rules, typically grid-based approaches that place orders at regular price intervals.

**Key Characteristics:**
- **Deterministic execution**: Rules-based logic without LLM dependencies
- **Performance-optimized**: Lower latency and compute costs
- **Backtestable**: Algorithmic nature enables historical simulation
- **Parameter-driven**: Strategy behavior controlled by numeric parameters

Both agent types share the same execution infrastructure, including the Decision Composer, Portfolio Manager, and Trading Executor.

---

## Strategy Execution Lifecycle

The strategy execution lifecycle follows a repeating cycle of compose → instruct → execute → persist. This sequence diagram illustrates the complete flow:

```mermaid
sequenceDiagram
    participant Agent as "Strategy Agent<br/>(Prompt or Grid)"
    participant Composer as "Decision Composer"
    participant Portfolio as "Portfolio Manager"
    participant Guardrails as "Risk Guardrails"
    participant Executor as "Trading Executor"
    participant Persist as "Persistence Layer"
    participant Repo as "StrategyRepository"
    
    Note over Agent,Repo: Compose Cycle Begins
    
    Agent->>Composer: "generate_decisions(market_data, portfolio)"
    Composer->>Portfolio: "get_current_positions()"
    Portfolio-->>Composer: "PositionSnapshot dict"
    
    Composer->>Composer: "analyze_market_and_portfolio()"
    Composer->>Composer: "generate_instructions()"
    
    Note over Composer: Creates TradeInstruction list<br/>with compose_id and rationale
    
    Composer->>Persist: "persist_compose_cycle(strategy_id, compose_id, ts_ms, rationale)"
    Persist->>Repo: "add_compose_cycle(...)"
    
    Composer->>Persist: "persist_instructions(strategy_id, compose_id, instructions)"
    Persist->>Repo: "add_instruction(...) for each"
    
    Composer-->>Agent: "List[TradeInstruction]"
    
    Note over Agent,Repo: Execution Phase
    
    loop For each TradeInstruction
        Agent->>Portfolio: "update_pending_order(instruction)"
        Portfolio->>Guardrails: "validate_trade(instruction)"
        
        alt Guardrail check passes
            Guardrails-->>Portfolio: "Approved"
            Portfolio->>Executor: "execute_trade(instruction)"
            Executor->>Executor: "place_order_via_ccxt()"
            Executor-->>Portfolio: "TradeHistoryEntry"
            Portfolio->>Persist: "persist_trade_history(strategy_id, trade)"
            Persist->>Repo: "add_detail_item(...)"
        else Guardrail check fails
            Guardrails-->>Portfolio: "Rejected (reason)"
            Note over Portfolio: Skip execution, log rejection
        end
    end
    
    Note over Agent,Repo: Portfolio Snapshot
    
    Portfolio->>Portfolio: "calculate_portfolio_metrics()"
    Portfolio->>Persist: "persist_portfolio_view(PortfolioView)"
    Persist->>Repo: "add_portfolio_snapshot(...)"
    Persist->>Repo: "add_holding_item(...) for positions"
    
    Note over Agent,Repo: Cycle complete, wait for next interval
```

**Sources:** [python/valuecell/server/services/strategy_persistence.py:12-130](), [python/valuecell/server/services/strategy_persistence.py:133-225](), [python/valuecell/server/services/strategy_persistence.py:298-328](), [python/valuecell/server/services/strategy_persistence.py:331-365]()

---

## Decision Composition

The Decision Composer generates `TradeInstruction` objects that specify the actions to take in the current cycle. Each compose cycle is identified by a unique `compose_id` and may produce zero or more instructions.

### Compose Cycle Persistence

The `persist_compose_cycle()` function stores metadata about each decision cycle:

```python
persist_compose_cycle(
    strategy_id: str,
    compose_id: str,
    ts_ms: Optional[int],
    cycle_index: Optional[int],
    rationale: Optional[str],
) -> bool
```

**Fields:**
- `compose_id`: Unique identifier for this decision cycle
- `ts_ms`: Timestamp in milliseconds when the cycle executed
- `cycle_index`: Sequential cycle number (0, 1, 2, ...)
- `rationale`: LLM-generated explanation of market analysis and decision logic

**Sources:** [python/valuecell/server/services/strategy_persistence.py:298-328]()

### Trade Instruction Generation

The `persist_instructions()` function stores the generated trade instructions:

```python
persist_instructions(
    strategy_id: str,
    compose_id: str,
    instructions: list[agent_models.TradeInstruction],
) -> int
```

Each `TradeInstruction` contains:
- `instruction_id`: Unique identifier for this instruction
- `instrument`: Trading symbol (e.g., "BTC/USDT")
- `action`: Trade action (`OPEN_LONG`, `OPEN_SHORT`, `CLOSE_LONG`, `CLOSE_SHORT`, `NOOP`)
- `side`: Order side (`BUY`, `SELL`)
- `quantity`: Trade size (absolute value)
- `leverage`: Leverage multiplier (for futures/margin trading)
- `meta`: Dictionary containing `rationale` and other contextual data

**Sources:** [python/valuecell/server/services/strategy_persistence.py:331-365]()

---

## Portfolio Management

The Portfolio Manager maintains in-memory state of all open positions and portfolio metrics. After each execution cycle, it generates a `PortfolioView` snapshot.

### PortfolioView Data Model

The `PortfolioView` model represents the complete portfolio state at a point in time:

| Field | Type | Description |
|-------|------|-------------|
| `strategy_id` | `str` | Strategy identifier |
| `ts` | `int` | Snapshot timestamp (milliseconds) |
| `free_cash` | `float` | Available cash balance |
| `total_value` | `float` | Total portfolio value (cash + positions) |
| `total_unrealized_pnl` | `float` | Sum of unrealized P&L across positions |
| `total_realized_pnl` | `float` | Cumulative realized P&L |
| `gross_exposure` | `float` | Sum of absolute notional values |
| `net_exposure` | `float` | Net directional exposure (long - short) |
| `positions` | `dict[str, PositionSnapshot]` | Current positions by symbol |

### PositionSnapshot Structure

Each position in the `positions` dictionary contains:

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Trading symbol |
| `quantity` | `float` | Position size (signed: + for long, - for short) |
| `avg_price` | `float` | Average entry price |
| `leverage` | `float` | Position leverage |
| `trade_type` | `TradeType` | `LONG` or `SHORT` |
| `unrealized_pnl` | `float` | Unrealized profit/loss |
| `unrealized_pnl_pct` | `float` | Unrealized P&L as percentage |

### Portfolio Persistence

The `persist_portfolio_view()` function writes the portfolio state to two tables:

1. **PortfolioSnapshot** table (aggregate metrics):
   - `cash`, `total_value`, `total_unrealized_pnl`, `total_realized_pnl`
   - `gross_exposure`, `net_exposure`
   - `snapshot_ts`: Timestamp of the snapshot

2. **StrategyHolding** table (per-symbol positions):
   - One row per symbol with non-zero quantity
   - `symbol`, `type`, `leverage`, `entry_price`, `quantity`
   - `unrealized_pnl`, `unrealized_pnl_pct`
   - `snapshot_ts`: Same timestamp as parent snapshot

**Sources:** [python/valuecell/server/services/strategy_persistence.py:133-225]()

---

## Trade Execution and History

### TradeHistoryEntry Persistence

After the Trading Executor completes each trade, it creates a `TradeHistoryEntry` that is persisted via `persist_trade_history()`:

```python
persist_trade_history(
    strategy_id: str, 
    trade: agent_models.TradeHistoryEntry
) -> Optional[dict]
```

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `trade_id` | `str` | Unique trade identifier |
| `compose_id` | `str` | Links to parent compose cycle |
| `instruction_id` | `str` | Links to originating instruction |
| `instrument.symbol` | `str` | Trading pair |
| `type` | `TradeType` | `LONG` or `SHORT` |
| `side` | `OrderSide` | `BUY` or `SELL` |
| `quantity` | `float` | Trade size (absolute value) |
| `leverage` | `float` | Applied leverage |
| `entry_price` | `float` | Entry price (for opens) |
| `exit_price` | `float` | Exit price (for closes) |
| `avg_exec_price` | `float` | Actual execution price |
| `realized_pnl` | `float` | Realized profit/loss |
| `realized_pnl_pct` | `float` | Realized P&L percentage |
| `unrealized_pnl` | `float` | Unrealized P&L (for open positions) |
| `notional_entry` | `float` | Entry notional value |
| `notional_exit` | `float` | Exit notional value |
| `fee_cost` | `float` | Trading fees paid |
| `holding_ms` | `int` | Position holding duration (milliseconds) |
| `entry_time` | `datetime` | Entry timestamp |
| `exit_time` | `datetime` | Exit timestamp (if closed) |
| `note` | `str` | Additional context or error messages |

**Timestamp Handling:**

The persistence layer prioritizes explicit timestamps:
1. Use `entry_ts` if provided
2. Fall back to `trade_ts` if `entry_ts` is missing
3. Use `exit_ts` for exit time
4. Default to current time if neither is available

**Sources:** [python/valuecell/server/services/strategy_persistence.py:12-130]()

---

## Strategy Lifecycle Management

### Strategy Status

Strategies transition through several states:

```python
class StrategyStatus(Enum):
    RUNNING = "RUNNING"
    STOPPED = "STOPPED"
    PAUSED = "PAUSED"
    ERROR = "ERROR"
```

Status management functions:

| Function | Purpose | Source |
|----------|---------|--------|
| `strategy_running(strategy_id)` | Check if strategy is actively running | [line 254-265]() |
| `set_strategy_status(strategy_id, status)` | Update strategy status | [line 268-284]() |
| `mark_strategy_stopped(strategy_id)` | Convenience method to stop strategy | [line 287-295]() |

**Status Check Logic:**

The `strategy_running()` function returns `True` only if:
1. The strategy exists in the database
2. The strategy's status field equals `"RUNNING"`

This check is used by persistence functions to avoid writing data for deleted strategies.

**Sources:** [python/valuecell/server/services/strategy_persistence.py:254-295]()

### Strategy Summary Persistence

The `persist_strategy_summary()` function updates the `strategy_metadata` JSON field with performance metrics and configuration:

```python
persist_strategy_summary(
    summary: agent_models.StrategySummary
) -> bool
```

The `StrategySummary` model contains:
- Strategy configuration (symbols, leverage, risk parameters)
- Performance metrics (win rate, Sharpe ratio, max drawdown)
- Execution statistics (total trades, avg holding time)

The summary is merged into existing metadata, preserving fields not included in the update.

**Sources:** [python/valuecell/server/services/strategy_persistence.py:228-251]()

---

## Service Layer: Data Retrieval

The `StrategyService` class provides methods for retrieving aggregated strategy data for API consumption.

### Strategy Holding Retrieval

```python
async def get_strategy_holding(strategy_id: str) -> Optional[StrategyHoldingData]
```

**Aggregation Logic:**

1. Fetch latest holdings from `strategy_holdings` table via `get_latest_holdings()`
2. Fetch latest portfolio snapshot via `get_latest_portfolio_snapshot()`
3. Filter out positions with zero quantity (fully closed)
4. Transform holdings into `PositionHoldingItem` objects:
   - Convert `LONG`/`SHORT` type to signed quantity
   - Extract numeric values from database fields
5. Return `StrategyHoldingData` with positions array and portfolio-level metrics

**Timestamp Priority:**
- Use `snapshot_ts` from portfolio snapshot if available
- Fall back to `snapshot_ts` from holdings table
- Default to current UTC time if neither exists

**Sources:** [python/valuecell/server/services/strategy_service.py:23-100]()

### Portfolio Summary Retrieval

```python
async def get_strategy_portfolio_summary(
    strategy_id: str
) -> Optional[StrategyPortfolioSummaryData]
```

Returns aggregated portfolio metrics:
- `cash`: Available cash balance
- `total_value`: Total portfolio value
- `total_pnl`: Combined realized + unrealized P&L
- `gross_exposure`: Sum of absolute position notionals
- `net_exposure`: Net directional exposure

**P&L Combination Logic:**
```python
total_pnl = (realized_pnl or 0.0) + (unrealized_pnl or 0.0)
```

If both fields are `None`, returns `None` for `total_pnl`.

**Sources:** [python/valuecell/server/services/strategy_service.py:102-131]()

### Strategy Detail Retrieval

```python
async def get_strategy_detail(
    strategy_id: str
) -> Optional[List[StrategyCycleDetail]]
```

**Aggregation Process:**

1. Fetch all compose cycles via `get_cycles(strategy_id)`
2. For each cycle:
   - Fetch instructions via `get_instructions_by_compose()`
   - Fetch execution details via `get_details_by_instruction_ids()`
   - Join instructions with details on `instruction_id`
3. Construct `StrategyActionCard` for each instruction:
   - Always include instruction data (planned action)
   - Conditionally include execution data (actual results)
   - Calculate holding time from entry/exit timestamps or use stored `holding_ms`
4. Group cards by cycle into `StrategyCycleDetail` objects

**Action Display Formatting:**

The action field is transformed for human readability:
```python
action_display = str(action).replace("_", " ").upper()
# Example: "open_long" → "OPEN LONG"
```

**Sources:** [python/valuecell/server/services/strategy_service.py:133-245]()

---

## Data Model Hierarchy

The strategy data model follows a four-level hierarchy:

```mermaid
graph TB
    Strategy["Strategy<br/>(id, name, status, config)"]
    Cycle["ComposeCycle<br/>(compose_id, rationale, compose_time)"]
    Instruction["Instruction<br/>(instruction_id, action, symbol, quantity)"]
    Detail["StrategyDetail<br/>(trade_id, entry_price, exit_price, pnl)"]
    Holding["StrategyHolding<br/>(symbol, quantity, unrealized_pnl)"]
    Portfolio["PortfolioSnapshot<br/>(cash, total_value, exposure)"]
    
    Strategy -->|"1:N"| Cycle
    Strategy -->|"1:N"| Holding
    Strategy -->|"1:N"| Portfolio
    Cycle -->|"1:N"| Instruction
    Instruction -->|"1:1"| Detail
    
    Strategy -.metadata.-> StrategySummary["StrategySummary<br/>(JSON in strategy_metadata)"]
```

**Relationships:**

1. **Strategy → ComposeCycle**: One strategy has many decision cycles
2. **ComposeCycle → Instruction**: Each cycle generates multiple instructions (including NOOP)
3. **Instruction → StrategyDetail**: Each instruction may result in zero or one execution detail
4. **Strategy → StrategyHolding**: Latest positions snapshot (multiple rows per strategy, one per symbol)
5. **Strategy → PortfolioSnapshot**: Historical portfolio-level metrics (time series)

**Data Consistency:**

- All persistence functions check strategy existence before writing
- If a strategy is deleted, writes are skipped with logged warnings
- Foreign key constraints prevent orphaned records at database level

**Sources:** [python/valuecell/server/services/strategy_persistence.py:1-366](), [python/valuecell/server/services/strategy_service.py:1-246]()

---

## Persistence Flow Summary

The following table summarizes the persistence flow for each data type:

| Data Type | Source Function | Repository Method | Table(s) Written |
|-----------|-----------------|-------------------|------------------|
| Compose Cycle | `persist_compose_cycle()` | `add_compose_cycle()` | `strategy_compose_cycles` |
| Instructions | `persist_instructions()` | `add_instruction()` | `strategy_instructions` |
| Trade Execution | `persist_trade_history()` | `add_detail_item()` | `strategy_details` |
| Portfolio Snapshot | `persist_portfolio_view()` | `add_portfolio_snapshot()` | `strategy_portfolio_snapshots` |
| Position Holdings | `persist_portfolio_view()` | `add_holding_item()` | `strategy_holdings` |
| Strategy Summary | `persist_strategy_summary()` | `upsert_strategy()` | `strategies.strategy_metadata` |

All persistence functions in [python/valuecell/server/services/strategy_persistence.py]() follow a consistent error handling pattern:
1. Check strategy existence
2. Return early if strategy not found (avoid recreating deleted strategies)
3. Transform domain models to database schema
4. Log errors and return `None`/`False` on failure
5. Return success indicator or inserted data on success

**Sources:** [python/valuecell/server/services/strategy_persistence.py:12-365]()

---

