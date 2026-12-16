<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Strategy Data Persistence · fetched 2026-11-12 -->

# Strategy Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/api/strategy.ts](frontend/src/api/strategy.ts)
- [frontend/src/components/valuecell/form/trading-strategy-form.tsx](frontend/src/components/valuecell/form/trading-strategy-form.tsx)
- [python/valuecell/server/api/routers/strategy.py](python/valuecell/server/api/routers/strategy.py)
- [python/valuecell/server/api/routers/strategy_api.py](python/valuecell/server/api/routers/strategy_api.py)
- [python/valuecell/server/api/routers/strategy_prompts.py](python/valuecell/server/api/routers/strategy_prompts.py)
- [python/valuecell/server/api/schemas/strategy.py](python/valuecell/server/api/schemas/strategy.py)
- [python/valuecell/server/db/models/strategy_prompt.py](python/valuecell/server/db/models/strategy_prompt.py)
- [python/valuecell/server/db/repositories/strategy_repository.py](python/valuecell/server/db/repositories/strategy_repository.py)
- [python/valuecell/server/services/strategy_service.py](python/valuecell/server/services/strategy_service.py)

</details>



## Purpose and Scope

This document describes the persistence layer for the trading strategy subsystem, covering how strategy configuration, portfolio state, trade history, and decision cycles are stored and retrieved from the database. The persistence layer implements the **Repository Pattern** to abstract database operations and provides a clean interface for the strategy runtime and API layers.

For information about the strategy runtime and execution flow, see [Strategy Agent and Runtime](#3.4.1). For details on API endpoints that expose this persisted data, see [Strategy Service and API](#3.4.2). For the execution gateway that generates the data being persisted, see [Exchange Integration](#3.4.3).

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:1-676](), [python/valuecell/server/services/strategy_service.py:1-422]()

---

## Persistence Architecture

ValueCell's strategy persistence layer consists of three main components:

| Layer | Component | Responsibility |
|-------|-----------|----------------|
| **Database Models** | SQLAlchemy ORM Models | Define table schemas and relationships |
| **Repository** | `StrategyRepository` | Abstract database operations with domain methods |
| **Service** | `StrategyService` | Aggregate and transform data for API consumption |

The repository provides a **singleton instance** via `get_strategy_repository()` for default operations, but also supports custom session injection for transactional contexts.

```mermaid
graph TB
    subgraph "Persistence Layer"
        Repo["StrategyRepository"]
        
        subgraph "Database Models"
            Strategy["Strategy<br/>(config, metadata)"]
            Holding["StrategyHolding<br/>(position snapshots)"]
            Portfolio["StrategyPortfolioView<br/>(aggregated metrics)"]
            Detail["StrategyDetail<br/>(execution records)"]
            Cycle["StrategyComposeCycle<br/>(decision cycles)"]
            Instr["StrategyInstruction<br/>(LLM instructions)"]
            Prompt["StrategyPrompt<br/>(prompt templates)"]
        end
        
        Repo --> Strategy
        Repo --> Holding
        Repo --> Portfolio
        Repo --> Detail
        Repo --> Cycle
        Repo --> Instr
        Repo --> Prompt
    end
    
    subgraph "Runtime Layer"
        Controller["Stream Controller"]
        DecisionCoord["Decision Coordinator"]
    end
    
    subgraph "Service Layer"
        Service["StrategyService"]
    end
    
    subgraph "API Layer"
        StratAPI["Strategy Router"]
    end
    
    Controller --> Repo
    DecisionCoord --> Repo
    
    Service --> Repo
    StratAPI --> Service
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:24-676](), [python/valuecell/server/services/strategy_service.py:27-161]()

---

## Database Schema

The strategy persistence schema consists of **7 tables** that capture different aspects of strategy execution:

### Schema Diagram

```mermaid
erDiagram
    strategies ||--o{ strategy_holdings : "has snapshots"
    strategies ||--o{ strategy_portfolio : "has metrics"
    strategies ||--o{ strategy_compose_cycles : "has cycles"
    strategies ||--o{ strategy_details : "has executions"
    strategy_compose_cycles ||--o{ strategy_instructions : "has instructions"
    strategy_instructions ||--o| strategy_details : "executed as"
    
    strategies {
        string strategy_id PK "Runtime identifier"
        string name "User-defined name"
        string status "running|stopped"
        json config "LLM/exchange/trading config"
        json strategy_metadata "Runtime metadata"
        datetime created_at
    }
    
    strategy_holdings {
        int id PK
        string strategy_id FK
        string symbol "e.g. BTC/USDT"
        string type "LONG|SHORT"
        float quantity
        float entry_price
        float leverage
        float unrealized_pnl
        float unrealized_pnl_pct
        datetime snapshot_ts "Snapshot timestamp"
    }
    
    strategy_portfolio {
        int id PK
        string strategy_id FK
        float cash
        float total_value "Cash + positions"
        float total_unrealized_pnl
        float total_realized_pnl
        float gross_exposure
        float net_exposure
        datetime snapshot_ts
    }
    
    strategy_compose_cycles {
        int id PK
        string strategy_id FK
        string compose_id "Cycle identifier"
        int cycle_index "1-based cycle number"
        text rationale "LLM reasoning"
        datetime compose_time
    }
    
    strategy_instructions {
        int id PK
        string strategy_id FK
        string compose_id FK
        string instruction_id "Unique instruction ID"
        string symbol
        string action "open_long|close_short|noop"
        string side "BUY|SELL"
        float quantity
        float leverage
        text note "LLM rationale"
    }
    
    strategy_details {
        int id PK
        string strategy_id FK
        string compose_id FK
        string instruction_id FK
        string trade_id
        string symbol
        string type "LONG|SHORT"
        string side "BUY|SELL"
        float quantity
        float entry_price
        float exit_price
        float avg_exec_price
        float realized_pnl
        float realized_pnl_pct
        float notional_entry
        float notional_exit
        float fee_cost
        int holding_ms "Holding duration"
        datetime entry_time
        datetime exit_time
        text note
    }
    
    strategy_prompts {
        string id PK "prompt-{uuid}"
        string name "Display name"
        text content "Full prompt text"
        datetime created_at
        datetime updated_at
    }
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:15-21](), [python/valuecell/server/db/models/strategy_prompt.py:16-35]()

### Table Descriptions

#### `strategies`
The **main strategy record** containing configuration and status. Each strategy has a unique `strategy_id` generated at runtime creation.

- **config**: JSON containing `llm_model_config`, `exchange_config`, `trading_config`
- **strategy_metadata**: Runtime metadata like `agent_name`, `trading_mode`, `stop_reason`

#### `strategy_holdings`
**Position-level snapshots** captured at each decision cycle. Records include:
- Individual position details (symbol, quantity, leverage)
- Unrealized PnL calculations
- Snapshot timestamp for time-series queries

#### `strategy_portfolio`
**Aggregated portfolio metrics** at each snapshot:
- Total portfolio value (cash + positions)
- Combined realized/unrealized PnL
- Gross/net exposure calculations

This table enables **efficient time-series queries** for equity curves without recalculating from holdings.

#### `strategy_compose_cycles`
Records each **decision cycle** with its unique `compose_id` and LLM rationale. The `cycle_index` provides ordering.

#### `strategy_instructions`
LLM-generated **trade instructions** before execution. Each instruction has:
- Action type (`open_long`, `close_short`, `noop`)
- Target quantity and leverage
- Rationale from LLM

#### `strategy_details`
**Execution-level records** linking instructions to actual fills:
- Average execution price
- Realized PnL on close
- Entry/exit timestamps and prices
- Fee costs

This table is populated **after** execution via the `Stream Controller`.

#### `strategy_prompts`
**Reusable prompt templates** for prompt-based strategies. Stores the full system prompt text with metadata.

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:36-127](), [python/valuecell/server/db/models/strategy_prompt.py:16-47]()

---

## Data Flow: Runtime to Persistence

The following diagram shows how data flows from strategy execution to database persistence:

```mermaid
sequenceDiagram
    participant Runtime as "Strategy Runtime"
    participant Coord as "Decision Coordinator"
    participant Controller as "Stream Controller"
    participant Repo as "StrategyRepository"
    participant DB as "SQLite Database"
    
    Note over Runtime,DB: Decision Cycle Start
    
    Runtime->>Coord: run_decision_cycle()
    Coord->>Coord: Compose with LLM
    
    Coord->>Repo: add_compose_cycle()
    Repo->>DB: INSERT strategy_compose_cycles
    
    loop For each instruction
        Coord->>Repo: add_instruction()
        Repo->>DB: INSERT strategy_instructions
    end
    
    Coord->>Coord: Execute via gateway
    Coord->>Coord: Update portfolio state
    
    Note over Runtime,DB: Persistence Phase
    
    Controller->>Repo: add_portfolio_snapshot()
    Repo->>DB: INSERT strategy_portfolio
    
    loop For each position
        Controller->>Repo: add_holding_item()
        Repo->>DB: INSERT strategy_holdings
    end
    
    loop For each execution
        Controller->>Repo: add_detail_item()
        Repo->>DB: INSERT strategy_details
    end
    
    Note over Runtime,DB: Cycle Complete
```

### Persistence Triggers

Data is persisted at specific lifecycle points:

| Event | Data Written | Method |
|-------|-------------|---------|
| **Decision composed** | Compose cycle + instructions | `add_compose_cycle()`, `add_instruction()` |
| **Cycle completed** | Portfolio snapshot + holdings | `add_portfolio_snapshot()`, `add_holding_item()` |
| **Position closed** | Execution details | `add_detail_item()` |
| **Strategy stopped** | Status update | `upsert_strategy()` |

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:382-446]()

---

## Repository Operations

The `StrategyRepository` provides domain-specific methods organized by entity type:

### Strategy Operations

```python
# Create or update strategy record
upsert_strategy(
    strategy_id: str,
    name: str | None = None,
    status: str | None = None,
    config: dict | None = None,
    metadata: dict | None = None
) -> Strategy | None
```

```python
# Retrieve strategy by runtime ID
get_strategy_by_strategy_id(strategy_id: str) -> Strategy | None
```

```python
# List strategies by status (e.g., for auto-resume)
list_strategies_by_status(statuses: list[str], limit: int | None = None) -> list[Strategy]
```

```python
# Delete strategy with cascade option
delete_strategy(strategy_id: str, cascade: bool = True) -> bool
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:36-128](), [python/valuecell/server/db/repositories/strategy_repository.py:615-655]()

### Portfolio Snapshot Operations

```python
# Insert aggregated portfolio snapshot
add_portfolio_snapshot(
    strategy_id: str,
    cash: float,
    total_value: float,
    total_unrealized_pnl: float | None,
    total_realized_pnl: float | None = None,
    gross_exposure: float | None = None,
    net_exposure: float | None = None,
    snapshot_ts: datetime | None = None
) -> StrategyPortfolioView | None
```

```python
# Get snapshots ordered by timestamp (descending by default)
get_portfolio_snapshots(
    strategy_id: str,
    limit: int | None = None,
    descending: bool = True
) -> list[StrategyPortfolioView]
```

```python
# Convenience methods for latest/first snapshot
get_latest_portfolio_snapshot(strategy_id: str) -> StrategyPortfolioView | None
get_first_portfolio_snapshot(strategy_id: str) -> StrategyPortfolioView | None
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:168-290]()

### Holdings Operations

```python
# Insert position snapshot
add_holding_item(
    strategy_id: str,
    symbol: str,
    type: str,  # LONG|SHORT
    leverage: float | None,
    entry_price: float | None,
    quantity: float,
    unrealized_pnl: float | None,
    unrealized_pnl_pct: float | None,
    snapshot_ts: datetime | None = None
) -> StrategyHolding | None
```

```python
# Get holdings for latest snapshot
get_latest_holdings(strategy_id: str) -> list[StrategyHolding]
```

```python
# Get holdings for specific timestamp
get_holdings_by_snapshot(strategy_id: str, snapshot_ts: datetime) -> list[StrategyHolding]
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:130-312]()

### Compose Cycle Operations

```python
# Record decision cycle
add_compose_cycle(
    strategy_id: str,
    compose_id: str,
    compose_time: datetime | None = None,
    cycle_index: int | None = None,
    rationale: str | None = None
) -> StrategyComposeCycle | None
```

```python
# Get cycles ordered by time descending
get_cycles(strategy_id: str, limit: int | None = None) -> list[StrategyComposeCycle]
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:382-466]()

### Instruction Operations

```python
# Record LLM instruction
add_instruction(
    strategy_id: str,
    compose_id: str,
    instruction_id: str,
    symbol: str,
    action: str | None,  # open_long|close_short|noop
    side: str | None,    # BUY|SELL
    quantity: float | None,
    leverage: float | None = None,
    note: str | None = None
) -> StrategyInstruction | None
```

```python
# Get instructions for a compose cycle
get_instructions_by_compose(strategy_id: str, compose_id: str) -> list[StrategyInstruction]
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:411-487]()

### Detail Operations

```python
# Record execution detail
add_detail_item(
    strategy_id: str,
    trade_id: str,
    symbol: str,
    type: str,
    side: str,
    leverage: float | None,
    quantity: float,
    entry_price: float | None,
    exit_price: float | None,
    unrealized_pnl: float | None,
    holding_ms: int | None,
    event_time: datetime | None,
    note: str | None = None,
    *,
    compose_id: str | None = None,
    instruction_id: str | None = None,
    avg_exec_price: float | None = None,
    realized_pnl: float | None = None,
    realized_pnl_pct: float | None = None,
    notional_entry: float | None = None,
    notional_exit: float | None = None,
    fee_cost: float | None = None,
    entry_time: datetime | None = None,
    exit_time: datetime | None = None
) -> StrategyDetail | None
```

```python
# Get execution details by instruction IDs
get_details_by_instruction_ids(strategy_id: str, instruction_ids: list[str]) -> list[StrategyDetail]
```

```python
# Get all details ordered by entry_time descending
get_details(strategy_id: str, limit: int | None = None) -> list[StrategyDetail]
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:314-531]()

### Prompt Operations

```python
# List all prompts
list_prompts() -> list[StrategyPrompt]
```

```python
# Create new prompt
create_prompt(name: str, content: str) -> StrategyPrompt | None
```

```python
# Get prompt by ID
get_prompt_by_id(prompt_id: str) -> StrategyPrompt | None
```

```python
# Delete prompt
delete_prompt(prompt_id: str) -> bool
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:534-613]()

---

## Service Layer Data Aggregation

The `StrategyService` class transforms raw repository data into API-friendly schemas. It handles complex aggregations and business logic:

### Service Method Overview

```mermaid
graph LR
    subgraph "StrategyService Methods"
        GetHolding["get_strategy_holding()<br/>Returns: StrategyHoldingData"]
        GetSummary["get_strategy_portfolio_summary()<br/>Returns: StrategyPortfolioSummaryData"]
        GetPerf["get_strategy_performance()<br/>Returns: StrategyPerformanceData"]
        GetDetail["get_strategy_detail()<br/>Returns: List[StrategyCycleDetail]"]
    end
    
    subgraph "Repository Layer"
        Repo["StrategyRepository"]
    end
    
    subgraph "Database"
        Holdings["strategy_holdings"]
        Portfolio["strategy_portfolio"]
        Strategy["strategies"]
        Cycles["strategy_compose_cycles"]
        Instructions["strategy_instructions"]
        Details["strategy_details"]
        Prompts["strategy_prompts"]
    end
    
    GetHolding --> Repo
    GetSummary --> Repo
    GetPerf --> Repo
    GetDetail --> Repo
    
    Repo --> Holdings
    Repo --> Portfolio
    Repo --> Strategy
    Repo --> Cycles
    Repo --> Instructions
    Repo --> Details
    Repo --> Prompts
```

**Sources**: [python/valuecell/server/services/strategy_service.py:27-421]()

### Holdings Aggregation

The `get_strategy_holding()` method combines:
- Latest position holdings from `strategy_holdings`
- Latest portfolio snapshot from `strategy_portfolio`

It **filters out closed positions** (quantity = 0) and normalizes position direction (LONG = positive, SHORT = negative quantity).

```python
# Example transformation
if quantity == 0:
    continue  # Skip closed positions
qty = float(quantity)
quantity_signed = qty if type == "LONG" else -qty if type == "SHORT" else qty
```

**Sources**: [python/valuecell/server/services/strategy_service.py:28-104]()

### Portfolio Summary Calculation

The `get_strategy_portfolio_summary()` method computes total PnL percentage using two approaches:

| Mode | Calculation Method |
|------|-------------------|
| **With baseline** | Uses first snapshot's `total_value` as initial capital |
| **Without baseline** | Infers initial capital from current value minus PnL |

```python
if base_value is not None and base_value != 0:
    # Option B: Explicit baseline
    total_pnl = (total_value or 0.0) - base_value
    total_pnl_pct = total_pnl / base_value
else:
    # Option A: Infer baseline
    current_pnl = total_pnl or 0.0
    denom = total_value - current_pnl
    if denom != 0:
        total_pnl_pct = current_pnl / denom
```

**Sources**: [python/valuecell/server/services/strategy_service.py:106-154]()

### Performance Data Assembly

The `get_strategy_performance()` method constructs a comprehensive performance overview by:

1. **Extracting flattened config fields** from strategy JSON:
   - LLM provider/model from `llm_model_config` or metadata
   - Exchange ID from `exchange_config`
   - Trading mode normalization (live/virtual)

2. **Resolving initial capital**:
   - **LIVE mode**: Reads from `metadata.initial_total_cash_live` (fast path) or first snapshot (fallback)
   - **VIRTUAL mode**: Uses `trading_config.initial_capital`

3. **Loading prompt template**:
   - Strictly uses `template_id` from `trading_config` to query `strategy_prompts`
   - No fallback to legacy fields

4. **Computing return rate**:
   ```python
   if initial_total_cash and initial_total_cash > 0 and total_value is not None:
       return_rate_pct = ((total_value - initial_total_cash) / initial_total_cash) * 100.0
   ```

**Sources**: [python/valuecell/server/services/strategy_service.py:199-307]()

### Trade Detail Aggregation

The `get_strategy_detail()` method produces a **hierarchical structure** of cycles → actions:

```mermaid
graph TB
    Cycles["get_cycles()"]
    
    subgraph "For each cycle"
        Instructions["get_instructions_by_compose()"]
        Details["get_details_by_instruction_ids()"]
        
        Merge["Merge instruction + detail"]
    end
    
    Output["List[StrategyCycleDetail]<br/>├─ compose_id, rationale<br/>└─ actions: List[StrategyActionCard]<br/>   ├─ instruction fields<br/>   └─ execution fields (if closed)"]
    
    Cycles --> Instructions
    Instructions --> Details
    Details --> Merge
    Merge --> Output
```

**Key transformations**:
- Calculates `holding_time_ms` from entry/exit times if not stored
- Normalizes action names (`open_long` → `OPEN LONG`)
- Merges instruction (always present) with optional execution detail (only for closed positions)

**Sources**: [python/valuecell/server/services/strategy_service.py:309-421]()

---

## Session Management

The repository supports **two session patterns**:

### Default Singleton Pattern
For read-only operations and simple writes:

```python
repo = get_strategy_repository()
strategy = repo.get_strategy_by_strategy_id(strategy_id)
```

The singleton uses the global database manager's session pool.

### Custom Session Injection
For transactional contexts (e.g., API endpoints with FastAPI dependency injection):

```python
@router.get("/strategies/")
async def get_strategies(db: Session = Depends(get_db)):
    repo = get_strategy_repository(db_session=db)
    strategies = repo.list_strategies_by_status(["running"])
    # Session managed by FastAPI dependency
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:27-33](), [python/valuecell/server/db/repositories/strategy_repository.py:662-669]()

---

## Cascade Deletion

The repository implements **logical cascade deletion** via the `delete_strategy()` method:

```python
def delete_strategy(strategy_id: str, cascade: bool = True) -> bool:
    """Delete strategy with optional cascade to related tables."""
    if cascade:
        # Delete holdings
        session.query(StrategyHolding).filter(...).delete()
        # Delete portfolio snapshots
        session.query(StrategyPortfolioView).filter(...).delete()
        # Delete execution details
        session.query(StrategyDetail).filter(...).delete()
    
    # Delete strategy record
    session.query(Strategy).filter(...).delete()
    session.commit()
    return True
```

This approach avoids foreign key constraints in the database schema while maintaining referential integrity at the application level.

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:615-655]()

---

## Strategy Type Normalization

Both the repository service and API router implement **strategy type normalization** to handle legacy data and various string formats:

### Normalization Logic

```python
def _normalize_strategy_type(meta: dict, cfg: dict) -> Optional[StrategyType]:
    # Priority 1: metadata.strategy_type
    val = meta.get("strategy_type")
    
    # Priority 2: config.trading_config.strategy_type
    if not val:
        val = (cfg.get("trading_config", {}) or {}).get("strategy_type")
    
    # Priority 3: infer from agent_name
    if val is None:
        agent_name = str(meta.get("agent_name") or "").lower()
        if "prompt" in agent_name:
            return StrategyType.PROMPT
        if "grid" in agent_name:
            return StrategyType.GRID
        return None
    
    # Normalize string variants
    raw = str(val).strip().lower()
    if raw.startswith("strategytype."):
        raw = raw.split(".", 1)[1]
    
    # Handle various formats: "prompt", "prompt based strategy", "PromptBasedStrategy", etc.
    # ...
```

**Supported input formats**:
- Enum-style: `StrategyType.PROMPT`, `StrategyType.GRID`
- Descriptive: `"prompt based strategy"`, `"grid strategy"`
- Compact: `"promptbasedstrategy"`, `"gridstrategy"`
- Short: `"prompt"`, `"grid"`

**Sources**: [python/valuecell/server/services/strategy_service.py:163-197](), [python/valuecell/server/api/routers/strategy.py:108-147]()

---

## Prompt Management

Strategy prompts are stored in the `strategy_prompts` table and managed via dedicated repository methods and API endpoints.

### Prompt Schema

| Field | Type | Description |
|-------|------|-------------|
| `id` | `String(100)` | Primary key: `"prompt-{uuid}"` |
| `name` | `String(200)` | Display name for UI selection |
| `content` | `Text` | Full system prompt text |
| `created_at` | `DateTime` | Creation timestamp |
| `updated_at` | `DateTime` | Last modification timestamp |

### Prompt Lifecycle

```mermaid
graph LR
    Create["POST /strategies/prompts/create<br/>create_prompt()"]
    Store["INSERT strategy_prompts"]
    List["GET /strategies/prompts<br/>list_prompts()"]
    Use["Strategy uses template_id"]
    Resolve["get_prompt_by_id()"]
    Delete["DELETE /strategies/prompts/{id}<br/>delete_prompt()"]
    
    Create --> Store
    Store --> List
    List --> Use
    Use --> Resolve
    Store --> Delete
```

### Usage in Strategy Creation

When a strategy is created with a `template_id`:

1. Frontend displays prompt selector from `GET /strategies/prompts`
2. User selects prompt by ID
3. Strategy stores `template_id` in `config.trading_config`
4. At runtime, strategy composes with resolved prompt text
5. Performance API loads prompt via `get_prompt_by_id(template_id)`

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:534-613](), [python/valuecell/server/api/routers/strategy_prompts.py:23-99](), [python/valuecell/server/db/models/strategy_prompt.py:16-47]()

---

## Auto-Resume Support

The repository provides `list_strategies_by_status()` to support **automatic strategy resumption** after process restart:

```python
def list_strategies_by_status(statuses: list[str], limit: int | None = None) -> list[Strategy]:
    """Return strategies whose status is in the provided list.
    
    Used by auto-resume logic to identify strategies that should be resumed
    after a process restart.
    """
    query = session.query(Strategy).filter(Strategy.status.in_(statuses))
    if limit:
        query = query.limit(limit)
    return query.all()
```

The orchestration layer queries for strategies with status `"running"` during application startup to restore active strategies.

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:51-74]()

---

## API Integration Points

The persistence layer integrates with the FastAPI backend through several routers:

### Strategy Router Endpoints

| Endpoint | Repository Methods | Service Methods |
|----------|-------------------|----------------|
| `GET /strategies/` | `get_strategy_by_strategy_id()` | `get_strategy_portfolio_summary()` |
| `GET /strategies/holding` | `get_latest_holdings()`, `get_latest_portfolio_snapshot()` | `get_strategy_holding()` |
| `GET /strategies/portfolio_summary` | `get_latest_portfolio_snapshot()`, `get_first_portfolio_snapshot()` | `get_strategy_portfolio_summary()` |
| `GET /strategies/performance` | `get_strategy_by_strategy_id()`, `get_latest_portfolio_snapshot()`, `get_prompt_by_id()` | `get_strategy_performance()` |
| `GET /strategies/detail` | `get_cycles()`, `get_instructions_by_compose()`, `get_details_by_instruction_ids()` | `get_strategy_detail()` |
| `GET /strategies/holding_price_curve` | `get_portfolio_snapshots()` | None (direct query) |
| `POST /strategies/stop` | `upsert_strategy()` | None |

### Prompts Router Endpoints

| Endpoint | Repository Methods |
|----------|-------------------|
| `GET /strategies/prompts` | `list_prompts()` |
| `POST /strategies/prompts/create` | `create_prompt()` |
| `DELETE /strategies/prompts/{id}` | `delete_prompt()` |

**Sources**: [python/valuecell/server/api/routers/strategy.py:42-524](), [python/valuecell/server/api/routers/strategy_prompts.py:30-99]()

---

## Key Design Patterns

### Repository Pattern
Abstracts database operations behind domain methods, enabling:
- **Testability**: Mock repository for unit tests
- **Session flexibility**: Singleton or injected session
- **Domain language**: Methods use business terms, not SQL

### Session Expunge Pattern
All repository methods call `session.expunge(item)` before returning, ensuring:
- Objects are detached from session
- No implicit lazy loading after method returns
- Safe to pass objects across thread boundaries

```python
strategy = session.query(Strategy).filter(...).first()
if strategy:
    session.expunge(strategy)  # Detach from session
return strategy
```

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:44-46]()

### Nullable Float Conversion
The service layer uses `_to_optional_float()` for safe numeric conversions:

```python
def _to_optional_float(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None
```

This handles edge cases in database numeric fields (e.g., string representations, NaN values).

**Sources**: [python/valuecell/server/services/strategy_service.py:18-24]()

---

## Performance Considerations

### Time-Series Queries
The `strategy_portfolio` table enables efficient equity curve queries without recalculating from holdings:

```python
# Fast path: pre-aggregated snapshots
snapshots = repo.get_portfolio_snapshots(strategy_id)
for snapshot in snapshots:
    time_str = snapshot.snapshot_ts.strftime("%Y-%m-%d %H:%M:%S")
    value = float(snapshot.total_value)
    curve_data.append([time_str, value])
```

**Sources**: [python/valuecell/server/api/routers/strategy.py:389-413]()

### Latest Holdings Query
The repository uses a **two-query pattern** for latest holdings:

1. Find max snapshot timestamp: `SELECT MAX(snapshot_ts)`
2. Filter by that timestamp: `WHERE snapshot_ts = ?`

This avoids expensive window functions while maintaining accuracy.

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:204-231]()

### Cascade Deletion
Manual cascade deletion avoids foreign key constraint checks, improving delete performance at the cost of explicit code maintenance.

**Sources**: [python/valuecell/server/db/repositories/strategy_repository.py:633-642]()

---

This persistence layer provides a robust foundation for the strategy trading system, with clear separation between data storage (repository), business logic (service), and API presentation (routers). The schema design balances normalization with query performance, and the repository pattern enables flexible testing and session management.

---

