<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Exchange Integration · fetched 2026-11-12 -->

# Exchange Integration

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

This document describes the **execution gateway pattern** used to integrate with cryptocurrency exchanges for strategy execution. The system provides a unified interface for both **paper trading** (simulated execution) and **live trading** (real exchange execution) through CCXT integration.

**Scope:**
- Exchange configuration models and trading modes
- Execution gateway architecture (paper vs live)
- CCXT integration for multi-exchange support
- Balance and position synchronization
- Market type handling (spot vs derivatives)
- Connection testing and validation

**Related Pages:**
- For strategy lifecycle and decision cycles, see [3.4.1](#3.4.1)
- For portfolio accounting and metrics, see portfolio service in [3.4.1](#3.4.1)
- For order execution and fills, see execution details in [3.4.1](#3.4.1)

---

## Exchange Configuration Model

The `ExchangeConfig` model defines all parameters needed to connect to an exchange and configure trading behavior.

**Core Configuration Fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `exchange_id` | `Optional[str]` | `None` | Exchange identifier (e.g., "binance", "okx", "bybit") |
| `trading_mode` | `TradingMode` | `VIRTUAL` | Execution mode: LIVE or VIRTUAL |
| `api_key` | `Optional[str]` | `None` | Exchange API key (required for LIVE) |
| `secret_key` | `Optional[str]` | `None` | Exchange secret key (required for LIVE) |
| `passphrase` | `Optional[str]` | `None` | API passphrase (required for OKX) |
| `wallet_address` | `Optional[str]` | `None` | Wallet address (required for Hyperliquid) |
| `private_key` | `Optional[str]` | `None` | Private key (required for Hyperliquid) |
| `testnet` | `bool` | `False` | Use testnet/sandbox mode |
| `market_type` | `MarketType` | `SWAP` | Market type: SPOT, FUTURE, or SWAP |
| `margin_mode` | `MarginMode` | `CROSS` | Margin mode: ISOLATED or CROSS |
| `fee_bps` | `float` | `10.0` | Trading fee in basis points for paper trading |

**Trading Modes:**

```python
class TradingMode(str, Enum):
    LIVE = "live"      # Real exchange execution
    VIRTUAL = "virtual"  # Paper trading simulation
```

**Market Types:**

```python
class MarketType(str, Enum):
    SPOT = "spot"      # Spot markets (direct asset ownership)
    FUTURE = "future"  # Delivery futures
    SWAP = "swap"      # Perpetual futures
```

**Margin Modes:**

```python
class MarginMode(str, Enum):
    ISOLATED = "isolated"  # Position-level margin isolation
    CROSS = "cross"        # Account-level shared margin
```

**Automatic Market Type Inference:**

When `market_type` is not provided, the system infers it from `max_leverage`:
- `max_leverage <= 1.0` → `SPOT`
- `max_leverage > 1.0` → `SWAP`

Sources: [python/valuecell/agents/common/trading/models.py:151-195](), [python/valuecell/agents/common/trading/models.py:19-24](), [python/valuecell/agents/common/trading/models.py:136-150](), [python/valuecell/agents/common/trading/models.py:288-320]()

---

## Execution Gateway Architecture

The execution gateway provides a **unified interface** for order execution across different trading modes. The system uses the **factory pattern** to create appropriate gateway implementations based on configuration.

### Gateway Interface Hierarchy

```mermaid
classDiagram
    class BaseExecutionGateway {
        <<abstract>>
        +execute(instructions, market_features) TxResult[]
        +fetch_balance() dict
        +fetch_positions() dict
        +test_connection() bool
        +close() void
    }
    
    class PaperExecutionGateway {
        -fee_bps: float
        -slippage_bps: float
        +execute() TxResult[]
    }
    
    class CCXTExecutionGateway {
        -exchange: ccxt.Exchange
        -exchange_id: str
        -market_type: MarketType
        +execute() TxResult[]
        +fetch_balance() dict
        +fetch_positions() dict
        +test_connection() bool
    }
    
    BaseExecutionGateway <|-- PaperExecutionGateway
    BaseExecutionGateway <|-- CCXTExecutionGateway
    
    note for PaperExecutionGateway "Used for VIRTUAL mode\nSimulates fills with fees"
    note for CCXTExecutionGateway "Used for LIVE mode\nReal exchange execution"
```

### Factory Pattern for Gateway Creation

```mermaid
graph TB
    UserRequest["UserRequest\n(exchange_config)"] --> Factory["create_execution_gateway()"]
    
    Factory --> Decision{"trading_mode?"}
    
    Decision -->|VIRTUAL| Paper["PaperExecutionGateway\n- No exchange connection\n- Simulated fills\n- Configurable fees"]
    
    Decision -->|LIVE| CCXT["create_ccxt_gateway()\n- Initialize CCXT exchange\n- Validate credentials\n- Set market options"]
    
    CCXT --> ExchangeCls["get_exchange_cls()\nccxtpro.{exchange_id}"]
    
    ExchangeCls --> Instance["CCXTExecutionGateway\n- Real API connection\n- Order submission\n- Balance/position sync"]
    
    Paper --> Return["BaseExecutionGateway"]
    Instance --> Return
```

**Factory Implementation:**

The gateway factory is located in `execution/factory.py` and called from runtime initialization:

[python/valuecell/agents/common/trading/_internal/runtime.py:24-56]()

Sources: [python/valuecell/agents/common/trading/_internal/runtime.py:24-56](), [python/valuecell/agents/common/trading/utils.py:280-286]()

---

## CCXT Integration

ValueCell uses **CCXT Pro** (async version) for exchange connectivity. CCXT provides a unified API across 100+ cryptocurrency exchanges.

### Exchange Class Resolution

```mermaid
graph LR
    ExchangeID["exchange_id: str\n'binance', 'okx', 'bybit'"] --> GetCls["get_exchange_cls()"]
    
    GetCls --> Import["ccxtpro.{exchange_id}"]
    
    Import --> Validate{"Exchange exists?"}
    
    Validate -->|Yes| Return["Exchange Class"]
    Validate -->|No| Error["RuntimeError:\n'Exchange not found'"]
```

**Implementation:**

```python
def get_exchange_cls(exchange_id: str):
    """Get CCXT exchange class by exchange ID."""
    exchange_cls = getattr(ccxtpro, exchange_id, None)
    if exchange_cls is None:
        raise RuntimeError(f"Exchange '{exchange_id}' not found in ccxt.pro")
    return exchange_cls
```

### Symbol Normalization

CCXT requires specific symbol formats. ValueCell normalizes user-provided symbols:

**Normalization Rules:**
- Replace dash with slash: `BTC-USD` → `BTC/USD`
- Add settle currency suffix: `BTC/USD` → `BTC/USD:USD`
- Preserve existing colon notation: `BTC/USDT:USDT` → unchanged

**Implementation:**

```python
def normalize_symbol(symbol: str) -> str:
    """Normalize symbol format for CCXT.
    
    Examples:
        BTC-USD -> BTC/USD:USD
        BTC-USDT -> BTC/USDT:USDT
        ETH-USD -> ETH/USD:USD
    """
    base_symbol = symbol.replace("-", "/")
    if ":" not in base_symbol:
        parts = base_symbol.split("/")
        if len(parts) == 2:
            base_symbol = f"{parts[0]}/{parts[1]}:{parts[1]}"
    return base_symbol
```

### Supported Exchanges

The system supports any exchange available in CCXT Pro, including:

| Exchange | `exchange_id` | Notes |
|----------|---------------|-------|
| Binance | `binance` | Spot, futures, swaps |
| OKX | `okx` | Requires passphrase |
| Bybit | `bybit` | Spot, derivatives |
| Hyperliquid | `hyperliquid` | Requires wallet_address + private_key |
| Gate.io | `gate` | Full support |
| Kraken | `kraken` | Spot, futures |

Sources: [python/valuecell/agents/common/trading/utils.py:255-278](), [python/valuecell/agents/common/trading/utils.py:280-286]()

---

## Live vs Virtual Trading Modes

### Virtual Mode (Paper Trading)

**PaperExecutionGateway** simulates order execution without connecting to a real exchange.

**Characteristics:**
- **No exchange connection** required
- **Instant fills** at current market price
- **Configurable slippage** (default: 5 bps)
- **Configurable fees** (default: 10 bps = 0.1%)
- **Deterministic behavior** for testing

**Execution Flow:**

```mermaid
sequenceDiagram
    participant Coord as DecisionCoordinator
    participant Gateway as PaperExecutionGateway
    participant Market as MarketFeatures
    
    Coord->>Gateway: execute(instructions, market_features)
    
    loop For each instruction
        Gateway->>Market: Extract current price
        Gateway->>Gateway: Calculate slippage
        Note over Gateway: slippage = random(-5bps, +5bps)
        Gateway->>Gateway: Apply execution price
        Note over Gateway: exec_price = price * (1 + slippage)
        Gateway->>Gateway: Calculate fee
        Note over Gateway: fee = notional * fee_bps
        Gateway->>Gateway: Create TxResult
        Note over Gateway: status=FILLED, filled_qty=requested_qty
    end
    
    Gateway-->>Coord: List[TxResult]
```

**When to Use Virtual Mode:**
- Strategy development and testing
- Backtesting with historical data
- Performance evaluation without risk
- No exchange API credentials needed

### Live Mode (Real Trading)

**CCXTExecutionGateway** executes real orders on exchanges using CCXT.

**Characteristics:**
- **Real API connection** with credentials
- **Actual order submission** to exchange
- **Market fills** subject to exchange conditions
- **Real fees** charged by exchange
- **Position and balance syncing**

**Execution Flow:**

```mermaid
sequenceDiagram
    participant Coord as DecisionCoordinator
    participant Gateway as CCXTExecutionGateway
    participant CCXT as ccxt.Exchange
    participant Exchange as Exchange API
    
    Coord->>Gateway: execute(instructions, market_features)
    
    loop For each instruction
        Gateway->>Gateway: Normalize symbol
        Gateway->>Gateway: Build order params
        Note over Gateway: type='market', side, amount, leverage
        
        Gateway->>CCXT: create_order(symbol, type, side, amount, price, params)
        CCXT->>Exchange: POST /api/v3/order
        Exchange-->>CCXT: Order response
        CCXT-->>Gateway: Order object
        
        Gateway->>Gateway: Parse order response
        Note over Gateway: Extract filled qty, avg price, fees
        Gateway->>Gateway: Create TxResult
    end
    
    Gateway-->>Coord: List[TxResult]
```

**Order Parameters:**

For derivatives markets, the gateway sets:
- **Position side**: `params['positionSide'] = 'LONG' | 'SHORT'`
- **Leverage**: `params['leverage'] = instruction.leverage`
- **Margin mode**: Set during exchange initialization

**When to Use Live Mode:**
- Production trading with real funds
- Testing on exchange testnet first
- Requires valid API credentials
- Higher latency and potential failures

Sources: [python/valuecell/agents/common/trading/_internal/coordinator.py:561-597](), [python/valuecell/agents/common/trading/_internal/runtime.py:24-56]()

---

## Balance and Position Syncing

In **LIVE mode**, the system synchronizes account state from the exchange at the start of each decision cycle.

### Balance Fetching

```mermaid
graph TB
    Start["Decision Cycle Start"] --> CheckMode{"trading_mode?"}
    
    CheckMode -->|VIRTUAL| SkipSync["Use in-memory portfolio"]
    
    CheckMode -->|LIVE| FetchBalance["fetch_free_cash_from_gateway()"]
    
    FetchBalance --> Balance["gateway.fetch_balance()"]
    
    Balance --> Parse["Parse CCXT balance response"]
    Parse --> Extract["Extract quote currencies\n(USDT, USD, USDC)"]
    
    Extract --> Aggregate["Aggregate free_cash and total_cash"]
    
    Aggregate --> UpdatePortfolio["Update PortfolioView\n- account_balance = total_cash\n- buying_power = free_cash\n- free_cash = free_cash"]
    
    SkipSync --> Continue["Continue cycle"]
    UpdatePortfolio --> Continue
```

**Implementation with Retry Logic:**

```python
async def fetch_free_cash_from_gateway(
    execution_gateway, 
    symbols: list[str], 
    retry_cnt: int = 0, 
    max_retries: int = 3
) -> Tuple[float, float]:
    """Fetch exchange balance and aggregate free cash for quote currencies.
    
    Returns:
        (free_cash, total_cash) tuple
    """
    try:
        balance = await execution_gateway.fetch_balance()
        # Parse balance structure: {'free': {...}, 'used': {...}, 'total': {...}}
        # or per-currency: {'USDT': {'free': x, 'used': y, 'total': z}}
        # Aggregate quote currencies from symbols
        return (free_cash, total_cash)
    except Exception as e:
        if retry_cnt < max_retries:
            await asyncio.sleep(random.uniform(retry_cnt, retry_cnt + 1))
            return await fetch_free_cash_from_gateway(
                execution_gateway, symbols, retry_cnt + 1, max_retries
            )
        raise
```

**Balance Structure Handling:**

The function handles two CCXT balance formats:
1. **Structured format**: `{'free': {'USDT': 1000}, 'used': {...}, 'total': {...}}`
2. **Per-currency format**: `{'USDT': {'free': 1000, 'used': 200, 'total': 1200}}`

### Position Fetching

```mermaid
graph TB
    FetchPos["fetch_positions_from_gateway()"] --> Request["gateway.fetch_positions()"]
    
    Request --> Response["Raw positions from exchange"]
    
    Response --> Parse["Parse each position"]
    
    Parse --> Extract["Extract fields:\n- symbol\n- contracts (quantity)\n- side (long/short)\n- entryPrice\n- markPrice\n- unrealizedPnl\n- leverage"]
    
    Extract --> Convert["Convert to PositionSnapshot"]
    
    Convert --> Map["Build Dict[symbol, PositionSnapshot]"]
    
    Map --> Update["Update PortfolioView.positions"]
```

**Position Snapshot Creation:**

```python
for position in raw_positions:
    if "symbol" in position:
        symbol = position.get("symbol").split(":")[0]  # Remove settle currency
        position_snapshot = PositionSnapshot(
            instrument=InstrumentRef(exchange_id=exchange_id, symbol=symbol),
            quantity=(
                position.get("contracts")
                if position.get("side") == "long"
                else -position.get("contracts")  # Negative for short
            ),
            avg_price=position.get("entryPrice"),
            mark_price=position.get("markPrice"),
            unrealized_pnl=position.get("unrealizedPnl"),
            notional=position.get("notional"),
            leverage=position.get("leverage") or 1,
            entry_ts=position.get("timestamp"),
            trade_type=TradeType.LONG if position.get("side") == "long" else TradeType.SHORT,
        )
        positions[symbol] = position_snapshot
```

### Syncing in Decision Coordinator

The `DefaultDecisionCoordinator.run_once()` method performs balance/position sync at the start of each cycle:

[python/valuecell/agents/common/trading/_internal/coordinator.py:110-159]()

**Spot vs Derivatives Handling:**

| Market Type | Account Balance | Buying Power | Free Cash |
|-------------|-----------------|--------------|-----------|
| **SPOT** | Free cash from balance | `max(0, account_balance)` | Same as account_balance |
| **DERIVATIVES** | Total cash (equity) from balance | Explicit free margin from balance | Free margin available |

Sources: [python/valuecell/agents/common/trading/utils.py:22-124](), [python/valuecell/agents/common/trading/utils.py:126-189](), [python/valuecell/agents/common/trading/_internal/coordinator.py:110-159]()

---

## Market Type Handling

The system handles **spot** and **derivatives** markets with different accounting and margin mechanics.

### Spot Trading

**Characteristics:**
- **Cash-based accounting**: Trades directly affect cash balance
- **No leverage**: `max_leverage = 1.0`
- **Asset ownership**: Buying increases holdings, selling decreases
- **Simple P&L**: `equity = cash + net_exposure`

**Cash Flow for Spot:**

```mermaid
graph LR
    Buy["BUY Order\nQty × Price"] --> DeductCash["Cash -= (qty × price + fees)"]
    
    Sell["SELL Order\nQty × Price"] --> AddCash["Cash += (qty × price - fees)"]
    
    DeductCash --> Portfolio["Portfolio\nCash + Holdings Value"]
    AddCash --> Portfolio
```

**Portfolio Calculation:**

```python
if market_type == MarketType.SPOT:
    # Cash changes with each trade
    if trade.side == TradeSide.BUY:
        account_balance -= notional  # Deduct purchase amount
        account_balance -= fee       # Deduct fees
    else:
        account_balance += notional  # Add sale proceeds
        account_balance -= fee       # Deduct fees
    
    # Equity = cash + market value of holdings
    equity = account_balance + net_exposure
    
    # Buying power = available cash
    buying_power = max(0.0, account_balance)
```

### Derivatives Trading

**Characteristics:**
- **Margin-based accounting**: Trades don't affect cash directly
- **Leverage support**: `max_leverage > 1.0` (e.g., 10x, 20x)
- **Position tracking**: Long/short positions with unrealized PnL
- **Complex P&L**: `equity = wallet_balance + unrealized_pnl`

**Cash Flow for Derivatives:**

```mermaid
graph TB
    Trade["Trade Executed"] --> NoNotional["No notional deduction from cash"]
    
    NoNotional --> Fee["Cash -= fees only"]
    
    Fee --> Realized{"Position closed?"}
    
    Realized -->|Yes| AddPnL["Cash += realized_pnl"]
    Realized -->|No| Track["Track unrealized_pnl"]
    
    AddPnL --> Equity["Equity = Cash + Unrealized PnL"]
    Track --> Equity
    
    Equity --> Margin["Margin Used = sum(notional / leverage)"]
    Margin --> BuyPower["Buying Power = Equity × MaxLev - GrossExposure"]
```

**Portfolio Calculation:**

```python
if market_type != MarketType.SPOT:
    # Cash only changes from realized PnL and fees
    account_balance -= fee
    account_balance += realized_delta  # When position closes
    
    # Compute unrealized PnL across all positions
    for pos in positions.values():
        unrealized_pnl += (mark_price - avg_price) * quantity
    
    # Equity = wallet balance + unrealized PnL
    equity = account_balance + unrealized_pnl
    
    # Buying power based on leverage
    max_leverage = constraints.max_leverage or 1.0
    buying_power = max(0.0, equity * max_leverage - gross_exposure)
    
    # Free cash = equity - required margin
    required_margin = sum(notional / position.leverage for each position)
    free_cash = max(0.0, equity - required_margin)
```

### Position Lifecycle Differences

| Aspect | Spot | Derivatives |
|--------|------|-------------|
| **Opening** | Cash decreases by notional + fees | No cash change, margin allocated |
| **Holding** | Asset on balance sheet | Position with unrealized PnL |
| **Closing** | Cash increases by sale proceeds - fees | Realized PnL added to cash, margin released |
| **Leverage** | None (1x) | Configurable (e.g., 10x) |
| **P&L Tracking** | Direct from cash balance | Unrealized → Realized on close |

Sources: [python/valuecell/agents/common/trading/portfolio/in_memory.py:20-371](), [python/valuecell/agents/common/trading/_internal/coordinator.py:110-164]()

---

## Connection Testing

Before creating a strategy, the system provides an endpoint to **validate exchange credentials** and connectivity.

### Test Connection Flow

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant API as POST /strategies/test-connection
    participant Factory as create_ccxt_gateway()
    participant Gateway as CCXTExecutionGateway
    participant Exchange as Exchange API
    
    UI->>API: ExchangeConfig\n(api_key, secret_key, passphrase)
    
    API->>API: Check trading_mode
    
    alt VIRTUAL mode
        API-->>UI: SuccessResponse("Success!")
    else LIVE mode
        API->>Factory: Create gateway with credentials
        Factory->>Gateway: Initialize CCXT exchange
        Gateway-->>Factory: Gateway instance
        
        Factory-->>API: Gateway
        
        API->>Gateway: test_connection()
        Gateway->>Exchange: Fetch balance (lightweight test)
        
        alt Connection successful
            Exchange-->>Gateway: Balance response
            Gateway-->>API: True
            API->>Gateway: close()
            API-->>UI: SuccessResponse("Success!")
        else Connection failed
            Exchange-->>Gateway: Error
            Gateway-->>API: False or Exception
            API->>Gateway: close()
            API-->>UI: HTTPException(400)\n"Connection failed"
        end
    end
```

### API Endpoint Implementation

The test endpoint is defined in the strategy agent router:

[python/valuecell/server/api/routers/strategy_agent.py:250-303]()

**Endpoint Details:**

- **Route**: `POST /strategies/test-connection`
- **Request**: `ExchangeConfig` with credentials
- **Response**: `SuccessResponse` or `HTTPException(400)`

**Validation Logic:**

1. **Virtual Mode**: Immediately return success (no exchange needed)
2. **Live Mode**:
   - Create `CCXTExecutionGateway` with provided credentials
   - Call `gateway.test_connection()` (fetches balance)
   - Return success if connection works
   - Return 400 error with message if connection fails
3. **Cleanup**: Always close gateway after test

**Error Messages:**

All errors are sanitized to avoid leaking sensitive credential information:
```python
raise HTTPException(
    status_code=400,
    detail="Connection failed. Please check your API Key, Secret Key, or Passphrase."
)
```

Sources: [python/valuecell/server/api/routers/strategy_agent.py:250-303]()

---

## Runtime Initialization

The strategy runtime performs **asynchronous gateway initialization** with automatic balance fetching for LIVE mode.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Agent as StrategyAgent
    participant Runtime as create_strategy_runtime()
    participant Factory as _create_execution_gateway()
    participant Gateway as ExecutionGateway
    participant Exchange as Exchange API
    
    Agent->>Runtime: Create runtime with UserRequest
    
    Runtime->>Factory: Create gateway async
    
    Factory->>Gateway: Initialize based on trading_mode
    
    alt LIVE mode
        Gateway->>Exchange: fetch_balance()
        Exchange-->>Gateway: Balance response
        Gateway->>Gateway: Parse balance
        Gateway->>Exchange: fetch_positions()
        Exchange-->>Gateway: Positions response
        Gateway->>Gateway: Parse positions
        
        Gateway->>Factory: Update UserRequest:\n- initial_free_cash = free_cash\n- initial_capital = total_cash\n- initial_positions = positions
    end
    
    Factory-->>Runtime: ExecutionGateway
    
    Runtime->>Runtime: Create StrategyRuntime:\n- Portfolio service\n- Features pipeline\n- Composer\n- Coordinator
    
    Runtime-->>Agent: StrategyRuntime
```

### Async Gateway Creation

The runtime uses an async factory to initialize gateways:

[python/valuecell/agents/common/trading/_internal/runtime.py:24-56]()

**Key Steps:**

1. **Create Gateway**: Call `create_execution_gateway()` with `ExchangeConfig`
2. **Live Mode Balance Fetch**: If `trading_mode == LIVE`:
   - Fetch free cash from exchange via `fetch_free_cash_from_gateway()`
   - Fetch positions from exchange via `fetch_positions_from_gateway()`
   - Update `UserRequest.trading_config`:
     - `initial_free_cash = free_cash`
     - `initial_capital = total_cash`
     - `initial_positions = positions`
3. **Validation**: Log error if LIVE mode has zero capital
4. **Return**: Return initialized gateway

### Initial Capital Configuration

**Virtual Mode:**
- Uses `initial_capital` from `TradingConfig` (user-provided)
- Default: 10,000 USD

**Live Mode:**
- **Overrides** `initial_capital` with actual exchange balance
- Ensures portfolio starts with real account state
- Critical for accurate P&L tracking

### Resume from Persisted State

When resuming an existing strategy (via `strategy_id_override`), the runtime:

1. **Fetches latest portfolio snapshot** from database
2. **Initializes portfolio service** with persisted state:
   - `free_cash = snapshot.cash`
   - `total_cash = snapshot.total_value - snapshot.total_unrealized_pnl`
3. **Loads cycle index** from latest compose cycle
4. **Continues** decision cycles from last state

[python/valuecell/agents/common/trading/_internal/runtime.py:120-202]()

Sources: [python/valuecell/agents/common/trading/_internal/runtime.py:24-56](), [python/valuecell/agents/common/trading/_internal/runtime.py:68-208](), [python/valuecell/agents/common/trading/_internal/runtime.py:120-147](), [python/valuecell/agents/common/trading/_internal/runtime.py:186-202]()

---

## Configuration Example

### Virtual Trading Configuration

```json
{
  "exchange_config": {
    "trading_mode": "virtual",
    "exchange_id": null,
    "market_type": "swap",
    "margin_mode": "cross",
    "fee_bps": 10.0
  },
  "trading_config": {
    "initial_capital": 10000.0,
    "max_leverage": 10.0,
    "symbols": ["BTC-USDT", "ETH-USDT"]
  }
}
```

### Live Trading Configuration (Binance Testnet)

```json
{
  "exchange_config": {
    "trading_mode": "live",
    "exchange_id": "binance",
    "api_key": "YOUR_API_KEY",
    "secret_key": "YOUR_SECRET_KEY",
    "testnet": true,
    "market_type": "swap",
    "margin_mode": "isolated"
  },
  "trading_config": {
    "max_leverage": 5.0,
    "symbols": ["BTC-USDT", "ETH-USDT"]
  }
}
```

### Live Trading Configuration (OKX)

```json
{
  "exchange_config": {
    "trading_mode": "live",
    "exchange_id": "okx",
    "api_key": "YOUR_API_KEY",
    "secret_key": "YOUR_SECRET_KEY",
    "passphrase": "YOUR_PASSPHRASE",
    "testnet": false,
    "market_type": "swap",
    "margin_mode": "cross"
  },
  "trading_config": {
    "max_leverage": 20.0,
    "symbols": ["BTC-USDT"]
  }
}
```

### Live Trading Configuration (Hyperliquid)

```json
{
  "exchange_config": {
    "trading_mode": "live",
    "exchange_id": "hyperliquid",
    "wallet_address": "0xYOUR_WALLET_ADDRESS",
    "private_key": "0xYOUR_PRIVATE_KEY",
    "market_type": "swap"
  },
  "trading_config": {
    "max_leverage": 50.0,
    "symbols": ["BTC-USD", "ETH-USD"]
  }
}
```

Sources: [python/valuecell/agents/common/trading/models.py:151-195]()

---

