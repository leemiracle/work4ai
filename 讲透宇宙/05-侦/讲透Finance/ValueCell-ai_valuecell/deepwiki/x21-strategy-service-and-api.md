<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Strategy Service and API · fetched 2026-11-12 -->

# Strategy Service and API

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

This document covers the **service layer** and **REST API layer** for strategy management in ValueCell's trading subsystem. It explains how strategy data (holdings, performance, portfolio summaries, trade details) is retrieved, computed, and exposed to the frontend through FastAPI endpoints.

For information about strategy runtime execution and decision cycles, see [Strategy Agent and Runtime](#3.4.1). For database persistence and repository patterns, see [Strategy Data Persistence](#3.4.4). For exchange execution and order routing, see [Exchange Integration](#3.4.3).

---

## Architecture Overview

The strategy service and API layer sits between the **Strategy Runtime** (which executes trading decisions) and the **persistence layer** (SQLite database). It provides **business logic** for data transformation and **REST endpoints** for frontend consumption.

### Layered Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        ReactQuery["React Query Hooks<br/>frontend/src/api/strategy.ts"]
    end
    
    subgraph "API Layer"
        StrategyRouter["Strategy Router<br/>strategy.py"]
        PromptsRouter["Prompts Router<br/>strategy_prompts.py"]
        StrategyAPI["Strategy API Aggregator<br/>strategy_api.py"]
    end
    
    subgraph "Service Layer"
        StrategyService["StrategyService<br/>strategy_service.py"]
    end
    
    subgraph "Persistence Layer"
        StrategyRepository["StrategyRepository<br/>strategy_repository.py"]
        SQLite["SQLite Database<br/>strategies, holdings,<br/>portfolio, details"]
    end
    
    ReactQuery -->|"HTTP REST"| StrategyAPI
    StrategyAPI --> StrategyRouter
    StrategyAPI --> PromptsRouter
    
    StrategyRouter --> StrategyService
    PromptsRouter --> StrategyRepository
    
    StrategyService --> StrategyRepository
    StrategyRepository --> SQLite
```

**Sources:** [python/valuecell/server/services/strategy_service.py:1-422](), [python/valuecell/server/api/routers/strategy.py:1-525](), [python/valuecell/server/api/routers/strategy_api.py:1-27]()

---

## Strategy Service Layer

The `StrategyService` class provides **stateless business logic** for computing strategy metrics and transforming database records into API-friendly data structures. It does not maintain state; all methods are `@staticmethod`.

### Class Structure

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_strategy_holding()` | Retrieve current positions for a strategy | `StrategyHoldingData` |
| `get_strategy_portfolio_summary()` | Compute aggregated portfolio metrics | `StrategyPortfolioSummaryData` |
| `get_strategy_performance()` | Calculate return rate and extract config | `StrategyPerformanceData` |
| `get_strategy_detail()` | Fetch trade cycle history with instructions | `List[StrategyCycleDetail]` |

**Sources:** [python/valuecell/server/services/strategy_service.py:27-421]()

---

### Holdings Computation

The `get_strategy_holding()` method retrieves the **latest positions snapshot** and enriches it with cash balance and exposure metrics.

#### Holdings Retrieval Flow

```mermaid
sequenceDiagram
    participant API as "FastAPI Router"
    participant Service as "StrategyService"
    participant Repo as "StrategyRepository"
    participant DB as "SQLite DB"
    
    API->>Service: get_strategy_holding(strategy_id)
    Service->>Repo: get_latest_holdings(strategy_id)
    Repo->>DB: SELECT * FROM strategy_holdings<br/>WHERE strategy_id = ?<br/>AND snapshot_ts = (SELECT MAX(...))
    DB-->>Repo: List[StrategyHolding]
    Repo-->>Service: holdings
    
    Service->>Repo: get_latest_portfolio_snapshot(strategy_id)
    Repo->>DB: SELECT * FROM strategy_portfolio<br/>WHERE strategy_id = ?<br/>ORDER BY snapshot_ts DESC LIMIT 1
    DB-->>Repo: StrategyPortfolioView
    Repo-->>Service: snapshot
    
    Service->>Service: Filter non-zero positions<br/>Map LONG/SHORT quantity signs<br/>Extract unrealized PnL
    Service-->>API: StrategyHoldingData
```

**Sources:** [python/valuecell/server/services/strategy_service.py:29-104](), [python/valuecell/server/db/repositories/strategy_repository.py:204-231]()

#### Position Mapping Logic

The service filters out fully closed positions and applies **sign conventions**:

- **LONG positions**: positive quantity
- **SHORT positions**: negative quantity
- Skip positions with `quantity == 0.0`

[python/valuecell/server/services/strategy_service.py:42-73]()

#### Data Transformation

The snapshot timestamp is extracted using this priority:
1. `snapshot.snapshot_ts` (from portfolio snapshot)
2. `holdings[0].snapshot_ts` (from holdings table)
3. `datetime.utcnow()` (fallback)

[python/valuecell/server/services/strategy_service.py:75-80]()

---

### Portfolio Summary

The `get_strategy_portfolio_summary()` method computes **total PnL** and **PnL percentage** by comparing the latest snapshot to the first (baseline) snapshot.

#### PnL Calculation Logic

The service supports **two calculation modes**:

| Mode | Condition | Formula |
|------|-----------|---------|
| **Explicit Baseline** | `first_snapshot.total_value` exists | `total_pnl = current_value - base_value`<br/>`total_pnl_pct = total_pnl / base_value` |
| **Inferred Baseline** | No first snapshot or `base_value == 0` | `baseline = current_value - current_pnl`<br/>`total_pnl_pct = current_pnl / baseline` |

[python/valuecell/server/services/strategy_service.py:115-141]()

#### Realized + Unrealized PnL Aggregation

The helper method `_combine_realized_unrealized()` sums both components:

```python
realized = snapshot.total_realized_pnl or 0.0
unrealized = snapshot.total_unrealized_pnl or 0.0
return realized + unrealized
```

[python/valuecell/server/services/strategy_service.py:156-160]()

**Sources:** [python/valuecell/server/services/strategy_service.py:106-154]()

---

### Performance Metrics

The `get_strategy_performance()` method extracts **flattened configuration fields** from the strategy's `config` and `metadata` dictionaries, computes **return rate**, and resolves the **final prompt** from the templates table.

#### Performance Data Flow

```mermaid
graph TB
    Service["StrategyService<br/>get_strategy_performance()"]
    Repo["StrategyRepository"]
    Strategy["strategies table"]
    Snapshot["strategy_portfolio table"]
    Prompts["strategy_prompts table"]
    
    Service -->|"get_strategy_by_strategy_id()"| Repo
    Repo -->|"SELECT * FROM strategies"| Strategy
    Strategy -->|"config, metadata"| Service
    
    Service -->|"get_latest_portfolio_snapshot()"| Repo
    Repo -->|"SELECT total_value"| Snapshot
    Snapshot -->|"total_value"| Service
    
    Service -->|"get_prompt_by_id(template_id)"| Repo
    Repo -->|"SELECT content FROM prompts"| Prompts
    Prompts -->|"final_prompt"| Service
    
    Service -->|"Extract LLM, exchange, symbols<br/>Compute return_rate_pct<br/>Resolve prompt"| Service
```

**Sources:** [python/valuecell/server/services/strategy_service.py:199-307]()

#### Initial Capital Resolution

The service resolves `initial_capital` based on **trading mode**:

| Mode | Source | Priority |
|------|--------|----------|
| **LIVE** | `metadata["initial_total_cash_live"]` | Set on first snapshot; fallback to `first_snapshot.total_value - total_unrealized_pnl` |
| **VIRTUAL** | `config.trading_config.initial_capital` | From user configuration |

[python/valuecell/server/services/strategy_service.py:228-255]()

#### Prompt Resolution

The service **strictly resolves prompts** via `template_id` with no fallback:

```python
template_id = trading_config.get("template_id")
if template_id:
    prompt_item = repo.get_prompt_by_id(template_id)
    if prompt_item:
        final_prompt = prompt_item.content
        prompt_name = prompt_item.name
```

[python/valuecell/server/services/strategy_service.py:259-273]()

#### Return Rate Calculation

```python
return_rate_pct = ((total_value - initial_capital) / initial_capital) * 100.0
```

[python/valuecell/server/services/strategy_service.py:281-292]()

---

### Strategy Details

The `get_strategy_detail()` method retrieves **compose cycles** with their associated **instructions** and **execution details**, combining data from three tables:

1. `strategy_compose_cycles` - cycle metadata
2. `strategy_instructions` - LLM-generated trade instructions
3. `strategy_details` - actual execution results

#### Detail Retrieval Flow

```mermaid
graph LR
    Service["StrategyService<br/>get_strategy_detail()"]
    
    subgraph "Data Sources"
        Cycles["strategy_compose_cycles"]
        Instructions["strategy_instructions"]
        Details["strategy_details"]
    end
    
    Service -->|"get_cycles()"| Cycles
    Service -->|"get_instructions_by_compose()"| Instructions
    Service -->|"get_details_by_instruction_ids()"| Details
    
    Service -->|"Join by compose_id,<br/>instruction_id"| Service
```

**Sources:** [python/valuecell/server/services/strategy_service.py:309-421]()

#### Data Merging Logic

For each compose cycle:
1. Fetch all instructions for the `compose_id`
2. Fetch execution details for the `instruction_id` list
3. Build a `detail_map` keyed by `instruction_id`
4. Join instructions with their corresponding details

[python/valuecell/server/services/strategy_service.py:318-324]()

#### Holding Time Calculation

The service computes `holding_time_ms` using this priority:
1. `detail.holding_ms` (if persisted)
2. `(exit_time - entry_time).total_seconds() * 1000` (computed)
3. `None` (if incomplete)

[python/valuecell/server/services/strategy_service.py:330-344]()

---

## REST API Endpoints

The API layer exposes **two routers** under the `/strategies` prefix:

1. **Strategy Router** - Core CRUD and data retrieval
2. **Prompts Router** - Prompt template management

### API Router Aggregation

```mermaid
graph TB
    FastAPI["FastAPI Application"]
    StrategyAPI["create_strategy_api_router()"]
    
    subgraph "Sub-Routers"
        StrategyRouter["create_strategy_router()<br/>/strategies/*"]
        AgentRouter["create_strategy_agent_router()<br/>/strategies/create,delete,test"]
        PromptsRouter["create_strategy_prompts_router()<br/>/strategies/prompts/*"]
    end
    
    FastAPI --> StrategyAPI
    StrategyAPI --> StrategyRouter
    StrategyAPI --> AgentRouter
    StrategyAPI --> PromptsRouter
```

**Sources:** [python/valuecell/server/api/routers/strategy_api.py:14-26]()

---

### Core Strategy Endpoints

The **Strategy Router** provides data retrieval endpoints:

| Endpoint | Method | Purpose | Returns |
|----------|--------|---------|---------|
| `/strategies/` | GET | List all strategies with filters | `StrategyListResponse` |
| `/strategies/holding` | GET | Get current positions | `StrategyHoldingFlatResponse` |
| `/strategies/portfolio_summary` | GET | Get aggregated metrics | `StrategyPortfolioSummaryResponse` |
| `/strategies/performance` | GET | Get return rate and config | `StrategyPerformanceResponse` |
| `/strategies/detail` | GET | Get trade history | `StrategyDetailResponse` |
| `/strategies/holding_price_curve` | GET | Get equity curve data | `StrategyCurveResponse` |
| `/strategies/stop` | POST | Stop a running strategy | `StrategyStatusSuccessResponse` |

**Sources:** [python/valuecell/server/api/routers/strategy.py:33-524]()

---

#### Strategy List Endpoint

The list endpoint supports **filtering** and **sorting**:

**Query Parameters:**
- `user_id` - Filter by owner
- `status` - Filter by `running` or `stopped`
- `name_filter` - Fuzzy match on name or strategy_id

**Response Enrichment:**
The endpoint computes `total_pnl` and `total_pnl_pct` by calling `StrategyService.get_strategy_portfolio_summary()` for each strategy:

[python/valuecell/server/api/routers/strategy.py:163-173]()

**Status Mapping:**
The endpoint normalizes status values:

```python
def map_status(raw: Optional[str]) -> str:
    return "running" if (raw or "").lower() == "running" else "stopped"
```

[python/valuecell/server/api/routers/strategy.py:86-87]()

**Sources:** [python/valuecell/server/api/routers/strategy.py:42-210]()

---

#### Holdings Endpoint

The holdings endpoint retrieves positions and **flattens** them into a simpler structure:

**Transformation:**
- Converts `StrategyHoldingData` (with nested `PositionHoldingItem[]`) to `StrategyHoldingFlatItem[]`
- Extracts `type` from `trade_type` or infers from quantity sign
- Uses `abs(quantity)` to always return positive values

[python/valuecell/server/api/routers/strategy.py:268-285]()

**Sources:** [python/valuecell/server/api/routers/strategy.py:251-296]()

---

#### Price Curve Endpoint

The price curve endpoint supports **two modes**:

| Mode | URL | Returns |
|------|-----|---------|
| **Single Strategy** | `?id=strategy-123` | 2D array: `[["Time", "Strategy Name"], [timestamp, value], ...]` |
| **All Strategies** | No `id` param | 2D array with multiple columns: `[["Time", "Strat1", "Strat2"], ...]` |

**Combined Curve Logic:**
1. Query all strategies (or limit with `?limit=N`)
2. Build per-strategy series: `{strategy_id: {time_str: value}}`
3. Compute union of all timestamps
4. Generate rows with `None` for missing data points

[python/valuecell/server/api/routers/strategy.py:414-477]()

**Sources:** [python/valuecell/server/api/routers/strategy.py:358-485]()

---

### Strategy Prompts Endpoints

The **Prompts Router** manages reusable prompt templates:

| Endpoint | Method | Purpose | Returns |
|----------|--------|---------|---------|
| `/strategies/prompts/` | GET | List all prompts | `PromptListResponse` |
| `/strategies/prompts/create` | POST | Create new prompt | `PromptCreateResponse` |
| `/strategies/prompts/{prompt_id}` | DELETE | Delete prompt | `PromptDeleteSuccessResponse` |

**Sources:** [python/valuecell/server/api/routers/strategy_prompts.py:23-99]()

#### List Prompts

Returns all prompts ordered by `updated_at DESC`:

[python/valuecell/server/api/routers/strategy_prompts.py:30-47]()

#### Create Prompt

Accepts `PromptCreateRequest` with `name` and `content`:

```python
class PromptCreateRequest(BaseModel):
    name: str
    content: str
```

[python/valuecell/server/api/schemas/strategy.py:232-234]()

The router calls `StrategyRepository.create_prompt()` which generates a UUID-based `id`:

[python/valuecell/server/api/routers/strategy_prompts.py:49-69]()

#### Delete Prompt

Deletes a prompt by `prompt_id` (UUID string). Returns `404` if not found:

[python/valuecell/server/api/routers/strategy_prompts.py:71-97]()

---

## API Schemas and Data Models

The API uses **Pydantic models** for request/response serialization, defined in [python/valuecell/server/api/schemas/strategy.py:1-287]().

### Strategy Summary Data

```python
class StrategySummaryData(BaseModel):
    strategy_id: str
    strategy_name: Optional[str]
    strategy_type: Optional[StrategyType]  # PROMPT or GRID
    status: Literal["running", "stopped"]
    stop_reason: Optional[str]
    trading_mode: Optional[Literal["live", "virtual"]]
    total_pnl: Optional[float]
    total_pnl_pct: Optional[float]
    created_at: Optional[datetime]
    exchange_id: Optional[str]
    model_id: Optional[str]
```

**Sources:** [python/valuecell/server/api/schemas/strategy.py:19-42]()

---

### Holdings Models

#### PositionHoldingItem

Represents a single position:

```python
class PositionHoldingItem(BaseModel):
    symbol: str
    quantity: float  # +long, -short
    avg_price: Optional[float]
    unrealized_pnl: Optional[float]
    unrealized_pnl_pct: Optional[float]
    leverage: Optional[float]
    trade_type: Optional[str]  # "LONG" or "SHORT"
```

[python/valuecell/server/api/schemas/strategy.py:55-75]()

#### StrategyHoldingData

Container for all positions + aggregated metrics:

```python
class StrategyHoldingData(BaseModel):
    strategy_id: str
    ts: int  # milliseconds
    cash: float
    positions: List[PositionHoldingItem]
    total_value: Optional[float]
    total_unrealized_pnl: Optional[float]
    gross_exposure: Optional[float]
    net_exposure: Optional[float]
```

[python/valuecell/server/api/schemas/strategy.py:77-102]()

---

### Performance Models

```python
class StrategyPerformanceData(BaseModel):
    strategy_id: str
    initial_capital: Optional[float]
    return_rate_pct: Optional[float]
    llm_provider: Optional[str]
    llm_model_id: Optional[str]
    exchange_id: Optional[str]
    strategy_type: Optional[StrategyType]
    trading_mode: Optional[Literal["live", "virtual"]]
    max_leverage: Optional[float]
    symbols: Optional[List[str]]
    prompt_name: Optional[str]
    prompt: Optional[str]
```

[python/valuecell/server/api/schemas/strategy.py:252-284]()

---

### Trade Detail Models

#### StrategyActionCard

Represents a single trade instruction with execution details:

```python
class StrategyActionCard(BaseModel):
    instruction_id: str
    symbol: str
    action: Optional[Literal["open_long", "open_short", "close_long", "close_short", "noop"]]
    side: Optional[Literal["BUY", "SELL"]]
    quantity: Optional[float]
    leverage: Optional[float]
    avg_exec_price: Optional[float]
    entry_price: Optional[float]
    exit_price: Optional[float]
    entry_at: Optional[datetime]
    exit_at: Optional[datetime]
    holding_time_ms: Optional[int]
    realized_pnl: Optional[float]
    rationale: Optional[str]
```

[python/valuecell/server/api/schemas/strategy.py:132-172]()

#### StrategyCycleDetail

Groups actions by compose cycle:

```python
class StrategyCycleDetail(BaseModel):
    compose_id: str
    cycle_index: int
    created_at: datetime
    rationale: Optional[str]
    actions: List[StrategyActionCard]
```

[python/valuecell/server/api/schemas/strategy.py:174-181]()

**Sources:** [python/valuecell/server/api/schemas/strategy.py:132-184]()

---

## Frontend Integration

The frontend uses **React Query hooks** to interact with the strategy API, defined in [frontend/src/api/strategy.ts:1-195]().

### Query Hooks

All query hooks use **5-second refetch intervals** for real-time updates:

| Hook | Endpoint | Enabled Condition |
|------|----------|-------------------|
| `useGetStrategyList()` | `/strategies/` | Always |
| `useGetStrategyDetails()` | `/strategies/detail` | `!!strategyId` |
| `useGetStrategyHoldings()` | `/strategies/holding` | `!!strategyId` |
| `useGetStrategyPriceCurve()` | `/strategies/holding_price_curve` | `!!strategyId` |
| `useGetStrategyPortfolioSummary()` | `/strategies/portfolio_summary` | `!!strategyId` |
| `useStrategyPerformance()` | `/strategies/performance` | `enabled: false` (manual) |

**Sources:** [frontend/src/api/strategy.ts:14-194]()

### Mutation Hooks

Mutation hooks **invalidate query cache** on success:

| Hook | Endpoint | Invalidates |
|------|----------|-------------|
| `useStopStrategy()` | `POST /strategies/stop` | `strategyList` |
| `useDeleteStrategy()` | `DELETE /strategies/delete` | `strategyList` |
| `useCreateStrategyPrompt()` | `POST /strategies/prompts/create` | `strategyPrompts` |
| `useDeleteStrategyPrompt()` | `DELETE /strategies/prompts/{id}` | `strategyPrompts` |

**Example:**
```typescript
const { mutate } = useStopStrategy();

mutate(strategyId, {
  onSuccess: () => {
    // React Query automatically invalidates strategyList
    queryClient.invalidateQueries({
      queryKey: API_QUERY_KEYS.STRATEGY.strategyList,
    });
  },
});
```

[frontend/src/api/strategy.ts:107-122]()

**Sources:** [frontend/src/api/strategy.ts:107-180]()

---

## Service-Repository Interaction

The `StrategyService` delegates all database access to `StrategyRepository`:

```mermaid
graph LR
    Service["StrategyService<br/>(business logic)"]
    Repo["StrategyRepository<br/>(data access)"]
    
    Service -->|"get_latest_holdings()"| Repo
    Service -->|"get_latest_portfolio_snapshot()"| Repo
    Service -->|"get_first_portfolio_snapshot()"| Repo
    Service -->|"get_strategy_by_strategy_id()"| Repo
    Service -->|"get_cycles()"| Repo
    Service -->|"get_instructions_by_compose()"| Repo
    Service -->|"get_details_by_instruction_ids()"| Repo
    Service -->|"get_prompt_by_id()"| Repo
```

**Key Design Principle:**
- **Service** = stateless transformations and calculations
- **Repository** = stateful database queries

**Sources:** [python/valuecell/server/services/strategy_service.py:29-421](), [python/valuecell/server/db/repositories/strategy_repository.py:24-676]()

---

## Error Handling Patterns

### Service Layer

The service layer uses **optional return types** and returns `None` on errors:

```python
async def get_strategy_holding(strategy_id: str) -> Optional[StrategyHoldingData]:
    repo = get_strategy_repository()
    holdings = repo.get_latest_holdings(strategy_id)
    if not holdings:
        return None
    # ...
```

[python/valuecell/server/services/strategy_service.py:29-33]()

### API Layer

The API layer converts `None` results to appropriate HTTP responses:

```python
data = await StrategyService.get_strategy_holding(id)
if not data:
    return SuccessResponse.create(
        data=[],
        msg="No holdings found for strategy",
    )
```

[python/valuecell/server/api/routers/strategy.py:261-266]()

For explicit failures, the API raises `HTTPException`:

```python
if raw_id.lower().startswith("invalid"):
    raise HTTPException(
        status_code=StatusCode.BAD_REQUEST,
        detail="Invalid strategy id"
    )
```

[python/valuecell/server/api/routers/strategy.py:225-230]()

**Sources:** [python/valuecell/server/api/routers/strategy.py:220-249]()

---

## Summary

The Strategy Service and API layer provides:

1. **StrategyService** - Business logic for holdings, performance, and trade details
2. **Strategy Router** - REST endpoints for data retrieval and lifecycle management
3. **Prompts Router** - CRUD operations for prompt templates
4. **Pydantic Schemas** - Type-safe request/response models
5. **React Query Hooks** - Frontend integration with automatic cache invalidation

This layer **transforms raw database records** into **frontend-consumable data structures** while **isolating business logic** from persistence details.

**Sources:** [python/valuecell/server/services/strategy_service.py:1-422](), [python/valuecell/server/api/routers/strategy.py:1-525](), [python/valuecell/server/api/routers/strategy_prompts.py:1-100](), [python/valuecell/server/api/routers/strategy_api.py:1-27](), [python/valuecell/server/api/schemas/strategy.py:1-287](), [frontend/src/api/strategy.ts:1-195]()

---

