<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 6 Brokerage Integration Tools · fetched 2026-11-12 -->

# Brokerage Integration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/tools/__init__.py](autohedge/tools/__init__.py)
- [autohedge/tools/e_trade_wrapper.py](autohedge/tools/e_trade_wrapper.py)
- [autohedge/tools/td_ameritrade.py](autohedge/tools/td_ameritrade.py)

</details>



## Purpose and Scope

This document provides an overview of the brokerage API client wrappers available in the AutoHedge system. These tools provide connectivity to real brokerage platforms for eventual order execution. Currently, these clients are standalone utilities not yet integrated into the main AutoHedge trading pipeline. They represent the planned execution layer that will enable the system to place actual trades based on agent-generated orders.

The three brokerage integrations are:
- **TD Ameritrade** - documented in [TD Ameritrade Client](#6.1)
- **E*TRADE** - documented in [E*TRADE Client](#6.2)  
- **TradeStation** - documented in [TradeStation Integration](#6.3)

For information about the core trading system that generates orders, see [Core Trading System](#3). For API-level access to AutoHedge, see [REST API Server](#4.2).

## Integration Status

The brokerage tools are currently in an **experimental state**. They are functional standalone clients but not yet connected to the main `AutoHedge` class execution flow. The system currently outputs order recommendations as JSON structures without actual execution.

```mermaid
graph TB
    subgraph "Current State"
        AutoHedge["AutoHedge Class<br/>(main.py)"]
        Output["AutoHedgeOutput<br/>(JSON order structure)"]
        AutoHedge --> Output
    end
    
    subgraph "Brokerage Tools - Standalone"
        TDA["TDAmeritradeClient<br/>(td_ameritrade.py)"]
        ETrade["ETradeClient<br/>(e_trade_wrapper.py)"]
        TS["TradeStation Functions<br/>(trade_station.py)"]
    end
    
    subgraph "Future Integration"
        Executor["Execution Layer<br/>(planned)"]
        Output -.->|"will feed into"| Executor
        Executor -.->|"will call"| TDA
        Executor -.->|"will call"| ETrade
        Executor -.->|"will call"| TS
    end
    
    style AutoHedge fill:#f9f9f9
    style Output fill:#f9f9f9
    style TDA fill:#e8e8e8
    style ETrade fill:#e8e8e8
    style TS fill:#e8e8e8
    style Executor fill:#fff
```

**Sources:** [README.md:1-509](), Diagram 1 and Diagram 4 from system overview

## Architecture and Location

All brokerage integration code resides in the `autohedge/tools/` directory:

| File | Class/Functions | Purpose |
|------|----------------|---------|
| `td_ameritrade.py` | `TDAmeritradeClient` | TD Ameritrade API wrapper with OAuth 2.0 |
| `e_trade_wrapper.py` | `ETradeClient` | E*TRADE API wrapper with OAuth 1.0a |
| `trade_station.py` | `confirm_order()` | TradeStation order confirmation |
| `__init__.py` | (empty) | Package marker |

**Sources:** [autohedge/tools/__init__.py:1-1](), [autohedge/tools/td_ameritrade.py:1-209](), [autohedge/tools/e_trade_wrapper.py:1-174]()

## Authentication Methods

Each brokerage uses a different authentication scheme, requiring distinct configuration:

```mermaid
flowchart LR
    subgraph TDAAuth["TD Ameritrade Authentication"]
        TDAEnv["Environment Variables:<br/>TD_API_KEY<br/>TD_ACCESS_TOKEN"]
        TDAClient["TDAmeritradeClient"]
        TDASession["requests.Session<br/>with Bearer token"]
        
        TDAEnv --> TDAClient
        TDAClient --> TDASession
    end
    
    subgraph ETradeAuth["E*TRADE Authentication"]
        ETradeEnv["Environment Variables:<br/>ETRADE_CONSUMER_KEY<br/>ETRADE_CONSUMER_SECRET<br/>ETRADE_OAUTH_TOKEN<br/>ETRADE_OAUTH_TOKEN_SECRET"]
        ETradeClient["ETradeClient"]
        OAuth1["OAuth1Session<br/>from requests_oauthlib"]
        
        ETradeEnv --> ETradeClient
        ETradeClient --> OAuth1
    end
    
    subgraph TSAuth["TradeStation Authentication"]
        TSToken["Bearer token<br/>(passed to function)"]
        TSFunc["confirm_order()"]
        TSToken --> TSFunc
    end
```

**Authentication Details:**

| Brokerage | Method | Required Credentials | Session Type |
|-----------|--------|---------------------|--------------|
| TD Ameritrade | OAuth 2.0 Bearer | `TD_API_KEY`, `TD_ACCESS_TOKEN` | `requests.Session` |
| E*TRADE | OAuth 1.0a | `ETRADE_CONSUMER_KEY`, `ETRADE_CONSUMER_SECRET`, `ETRADE_OAUTH_TOKEN`, `ETRADE_OAUTH_TOKEN_SECRET` | `OAuth1Session` |
| TradeStation | Bearer token | Token passed as parameter | Direct function call |

**Sources:** [autohedge/tools/td_ameritrade.py:34-52](), [autohedge/tools/e_trade_wrapper.py:24-50](), Diagram 4 from system overview

## Common Client Functionality

All brokerage clients implement similar core capabilities, though with different implementations:

```mermaid
classDiagram
    class TDAmeritradeClient {
        +String api_key
        +String access_token
        +String account_id
        +Session session
        +place_order(order_payload)
        +get_account_info()
        +build_order(symbol, quantity, action, price)
        -_make_request(method, endpoint, kwargs)
    }
    
    class ETradeClient {
        +String consumer_key
        +String consumer_secret
        +String oauth_token
        +String oauth_token_secret
        +String account_id
        +OAuth1Session oauth_session
        +place_order(account_id, symbol, quantity, action, price)
        +get_account_info()
        +logout()
    }
    
    class BrokerageCapabilities {
        <<interface>>
        +place_order()
        +get_account_info()
    }
    
    BrokerageCapabilities <|.. TDAmeritradeClient
    BrokerageCapabilities <|.. ETradeClient
```

**Core Operations:**

1. **Order Placement** - All clients support market and limit orders
2. **Account Information** - Retrieve balances and positions
3. **Order Construction** - Build properly formatted order payloads

**Sources:** [autohedge/tools/td_ameritrade.py:93-174](), [autohedge/tools/e_trade_wrapper.py:53-127]()

## Order Payload Structure

Each brokerage requires a different order payload format:

### TD Ameritrade Order Structure

The `build_order()` method at [autohedge/tools/td_ameritrade.py:131-174]() constructs:

```python
{
    "orderType": "LIMIT" | "MARKET",
    "session": "NORMAL",
    "duration": "DAY",
    "orderStrategyType": "SINGLE",
    "orderLegCollection": [
        {
            "instruction": "BUY" | "SELL",
            "quantity": int,
            "instrument": {
                "symbol": str,
                "assetType": "EQUITY"
            }
        }
    ],
    "price": float  # Optional, for limit orders
}
```

### E*TRADE Order Structure

The `place_order()` method at [autohedge/tools/e_trade_wrapper.py:53-104]() constructs:

```python
{
    "orderType": "LIMIT" | "MARKET",
    "clientOrderId": str,
    "orderAction": "BUY" | "SELL",
    "instrument": [
        {
            "symbol": str,
            "quantity": int,
            "orderAction": "BUY" | "SELL"
        }
    ],
    "priceType": "LIMIT" | "MARKET",
    "limitPrice": float,  # Optional
    "marketSession": "REGULAR",
    "orderTerm": "GOOD_FOR_DAY"
}
```

**Sources:** [autohedge/tools/td_ameritrade.py:131-174](), [autohedge/tools/e_trade_wrapper.py:53-104]()

## Request Flow and Error Handling

### TD Ameritrade Request Flow

```mermaid
sequenceDiagram
    participant Client as "TDAmeritradeClient"
    participant Retry as "tenacity<br/>retry decorator"
    participant Session as "requests.Session"
    participant API as "TD Ameritrade API"
    
    Client->>Retry: "_make_request(method, endpoint)"
    Retry->>Session: "request(method, url)"
    Session->>API: "HTTP Request<br/>(Bearer token in header)"
    
    alt Success
        API-->>Session: "200 OK"
        Session-->>Retry: "Response"
        Retry-->>Client: "Response"
    else HTTP Error
        API-->>Session: "4xx/5xx Error"
        Session-->>Retry: "HTTPError"
        Retry->>Retry: "Wait exponential backoff"
        Retry->>Session: "Retry (up to 3 attempts)"
    else Request Exception
        Session-->>Retry: "RequestException"
        Retry->>Retry: "Wait exponential backoff"
        Retry->>Session: "Retry"
    end
```

The `_make_request()` method at [autohedge/tools/td_ameritrade.py:58-91]() implements retry logic using the `tenacity` library:

- **Retry Strategy:** Up to 3 attempts with exponential backoff
- **Backoff Parameters:** Multiplier=1, min=2s, max=10s
- **Error Types:** Handles `HTTPError` and `RequestException`

**Sources:** [autohedge/tools/td_ameritrade.py:58-91]()

### E*TRADE Request Flow

The E*TRADE client at [autohedge/tools/e_trade_wrapper.py:53-127]() uses simpler error handling without automatic retries. Each method catches exceptions and logs errors using `loguru`.

**Sources:** [autohedge/tools/e_trade_wrapper.py:53-127]()

## Logging and Monitoring

All brokerage clients use the `loguru` library for structured logging:

| Event Type | Log Level | Location |
|------------|-----------|----------|
| Client initialization | `SUCCESS` | [td_ameritrade.py:54-56](), [e_trade_wrapper.py:51]() |
| Request start | `INFO` | [td_ameritrade.py:78-80]() |
| Order placement | `SUCCESS` | [td_ameritrade.py:110](), [e_trade_wrapper.py:100]() |
| Account info fetch | `SUCCESS` | [td_ameritrade.py:128](), [e_trade_wrapper.py:122]() |
| HTTP errors | `ERROR` | [td_ameritrade.py:85-87]() |
| Request errors | `ERROR` | [td_ameritrade.py:90]() |
| Generic failures | `ERROR` | [e_trade_wrapper.py:103](), [e_trade_wrapper.py:126]() |

**Example log output:**
```
2024-01-15 at 10:30:45 | SUCCESS | TD Ameritrade Client initialized successfully.
2024-01-15 at 10:30:46 | INFO | Making POST request to https://api.tdameritrade.com/v1/accounts/123/orders
2024-01-15 at 10:30:47 | SUCCESS | Order placed successfully.
```

**Sources:** [autohedge/tools/td_ameritrade.py:54-56](), [autohedge/tools/td_ameritrade.py:78-80](), [autohedge/tools/e_trade_wrapper.py:51]()

## API Base URLs

Each client connects to a different API endpoint:

| Brokerage | Base URL | Defined At |
|-----------|----------|------------|
| TD Ameritrade | `https://api.tdameritrade.com/v1` | [td_ameritrade.py:19]() |
| E*TRADE | `https://api.etrade.com/v1` | [e_trade_wrapper.py:18]() |
| TradeStation | (varies by function) | (not centralized) |

**Sources:** [autohedge/tools/td_ameritrade.py:19](), [autohedge/tools/e_trade_wrapper.py:18]()

## Integration with AutoHedge Output

The `AutoHedgeOutput` model from the core system generates order structures that will eventually feed into these brokerage clients:

```mermaid
graph LR
    subgraph "AutoHedge Core Output"
        ExecutionAgent["ExecutionAgent<br/>(main.py)"]
        OrderDict["order: Dict<br/>(in AutoHedgeOutput)"]
        ExecutionAgent --> OrderDict
    end
    
    subgraph "Future Execution Layer"
        Mapper["Order Mapper<br/>(planned)"]
        OrderDict -.->|"will map to"| Mapper
    end
    
    subgraph "Brokerage Clients"
        TDABuild["TDAmeritradeClient<br/>.build_order()"]
        ETradeBuild["ETradeClient<br/>.place_order()"]
        
        Mapper -.->|"will call"| TDABuild
        Mapper -.->|"will call"| ETradeBuild
    end
    
    subgraph "Broker APIs"
        TDAAPI["TD Ameritrade API"]
        ETradeAPI["E*TRADE API"]
        
        TDABuild -.-> TDAAPI
        ETradeBuild -.-> ETradeAPI
    end
```

The order dictionary in `AutoHedgeOutput` contains fields like `symbol`, `action`, `quantity`, and `price` that correspond to parameters in the brokerage client methods.

**Sources:** [README.md:109-120](), [autohedge/tools/td_ameritrade.py:131-149](), [autohedge/tools/e_trade_wrapper.py:53-90]()

## Usage Examples

### TD Ameritrade Client Initialization

From [autohedge/tools/td_ameritrade.py:178-209]():

```python
from autohedge.tools.td_ameritrade import TDAmeritradeClient

# Initialize with environment variables
client = TDAmeritradeClient(accound_id="your_account_id")

# Build and place order
buy_order = client.build_order(
    symbol="AAPL",
    quantity=10,
    action="BUY",
    price=150.00
)
response = client.place_order(order_payload=buy_order)

# Get account information
account_info = client.get_account_info()
```

### E*TRADE Client Initialization

From [autohedge/tools/e_trade_wrapper.py:142-146]():

```python
from autohedge.tools.e_trade_wrapper import ETradeClient

# Initialize with environment variables
client = ETradeClient(
    account_id=os.getenv("ETRADE_ACCOUNT_ID"),
    production_url="https://api.etrade.com/v1"
)

# Get account info
account_info = client.get_account_info()
```

**Sources:** [autohedge/tools/td_ameritrade.py:178-209](), [autohedge/tools/e_trade_wrapper.py:142-146]()

## Environment Configuration

Required environment variables for each client:

### TD Ameritrade
```bash
TD_API_KEY=your_api_key
TD_ACCESS_TOKEN=your_oauth_token
```

### E*TRADE
```bash
ETRADE_CONSUMER_KEY=your_consumer_key
ETRADE_CONSUMER_SECRET=your_consumer_secret
ETRADE_OAUTH_TOKEN=your_oauth_token
ETRADE_OAUTH_TOKEN_SECRET=your_oauth_token_secret
ETRADE_ACCOUNT_ID=your_account_id
```

All clients use `dotenv` to load these from a `.env` file at [autohedge/tools/td_ameritrade.py:11]() and [autohedge/tools/e_trade_wrapper.py:8]().

**Sources:** [autohedge/tools/td_ameritrade.py:8-11](), [autohedge/tools/e_trade_wrapper.py:4-8](), [autohedge/tools/td_ameritrade.py:34-44](), [autohedge/tools/e_trade_wrapper.py:24-43]()

## Limitations and Future Work

**Current Limitations:**

1. **No Integration:** Clients are not connected to the main `AutoHedge` workflow
2. **Manual Execution:** Orders must be placed by directly calling client methods
3. **No Order Management:** No tracking of order status after placement
4. **Limited Testing:** Clients include example usage but no comprehensive test suite
5. **No Unified Interface:** Each client has slightly different method signatures

**Planned Enhancements:**

1. **Execution Layer:** A unified execution adapter that translates `AutoHedgeOutput` orders to brokerage-specific formats
2. **Order Tracking:** Database or file-based tracking of order status
3. **Position Management:** Integration with account positions to prevent over-allocation
4. **Multi-Broker Support:** Ability to route orders to different brokers based on strategy
5. **Paper Trading:** Simulated execution mode for testing

**Sources:** Diagram 5 from system overview, [README.md:1-509]()

## Related Documentation

For detailed information about specific brokerage clients:
- [TD Ameritrade Client](#6.1) - Complete API reference for TD Ameritrade integration
- [E*TRADE Client](#6.2) - Complete API reference for E*TRADE integration
- [TradeStation Integration](#6.3) - TradeStation order confirmation workflow

For information about the order generation process:
- [Execution Agent](#3.6) - Agent that generates order recommendations
- [Data Models and Output Format](#3.7) - Structure of the order dictionary in `AutoHedgeOutput`

---

