<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 5 Exchange Integration · fetched 2026-11-12 -->

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/gateways/bitfinex.ts](src/service/gateways/bitfinex.ts)
- [src/service/gateways/coinbase.ts](src/service/gateways/coinbase.ts)
- [src/service/gateways/hitbtc.ts](src/service/gateways/hitbtc.ts)
- [src/service/gateways/nullgw.ts](src/service/gateways/nullgw.ts)
- [src/service/gateways/okcoin.ts](src/service/gateways/okcoin.ts)

</details>



This page provides an overview of the exchange integration system in Tribeca, explaining how the trading bot connects to various cryptocurrency exchanges. The document covers the gateway architecture, implementation of exchange-specific components, and how data flows between exchanges and the trading engine. For information about the broker system that uses these gateways, see [Broker System](#3).

## Overview

Tribeca's exchange integration layer provides a unified interface to interact with different cryptocurrency exchanges, abstracting away the differences in their APIs, data formats, and authentication mechanisms. The system follows a modular design pattern where each exchange has its own implementation of standard gateway interfaces.

The exchange integration layer serves three primary functions:
- Retrieving market data (order books, trades)
- Executing trading operations (submitting, canceling, and replacing orders)
- Managing position information (account balances)

### Gateway Architecture Diagram

```mermaid
classDiagram
    class CombinedGateway {
        +md: IMarketDataGateway
        +oe: IOrderEntryGateway
        +pg: IPositionGateway
        +base: IExchangeDetailsGateway
    }
    
    class IMarketDataGateway {
        +MarketData: EventEmitter
        +MarketTrade: EventEmitter
        +ConnectChanged: EventEmitter
    }
    
    class IOrderEntryGateway {
        +OrderUpdate: EventEmitter
        +ConnectChanged: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
        +cancelsByClientOrderId: boolean
    }
    
    class IPositionGateway {
        +PositionUpdate: EventEmitter
    }
    
    class IExchangeDetailsGateway {
        +hasSelfTradePrevention: boolean
        +exchange(): Exchange
        +makeFee(): number
        +takeFee(): number
        +name(): string
    }
    
    CombinedGateway --> IMarketDataGateway
    CombinedGateway --> IOrderEntryGateway
    CombinedGateway --> IPositionGateway
    CombinedGateway --> IExchangeDetailsGateway
    
    IMarketDataGateway <|.. CoinbaseMarketDataGateway
    IMarketDataGateway <|.. HitBtcMarketDataGateway
    IMarketDataGateway <|.. BitfinexMarketDataGateway
    IMarketDataGateway <|.. OkCoinMarketDataGateway
    IMarketDataGateway <|.. NullMarketDataGateway
    
    IOrderEntryGateway <|.. CoinbaseOrderEntryGateway
    IOrderEntryGateway <|.. HitBtcOrderEntryGateway
    IOrderEntryGateway <|.. BitfinexOrderEntryGateway
    IOrderEntryGateway <|.. OkCoinOrderEntryGateway
    IOrderEntryGateway <|.. NullOrderGateway
    
    IPositionGateway <|.. CoinbasePositionGateway
    IPositionGateway <|.. HitBtcPositionGateway
    IPositionGateway <|.. BitfinexPositionGateway
    IPositionGateway <|.. OkCoinPositionGateway
    IPositionGateway <|.. NullPositionGateway
    
    IExchangeDetailsGateway <|.. CoinbaseBaseGateway
    IExchangeDetailsGateway <|.. HitBtcBaseGateway
    IExchangeDetailsGateway <|.. BitfinexBaseGateway
    IExchangeDetailsGateway <|.. OkCoinBaseGateway
    IExchangeDetailsGateway <|.. NullGatewayDetails
```

Sources: [src/service/gateways/coinbase.ts](), [src/service/gateways/hitbtc.ts](), [src/service/gateways/bitfinex.ts](), [src/service/gateways/okcoin.ts](), [src/service/gateways/nullgw.ts]()

## Core Gateway Interfaces

The exchange integration layer is built around four key interfaces that every exchange must implement:

### IMarketDataGateway

Responsible for retrieving and processing market data from exchanges.

```typescript
interface IMarketDataGateway {
    MarketData: Evt<Models.Market>;            // Order book updates
    MarketTrade: Evt<Models.GatewayMarketTrade>; // Trade executions
    ConnectChanged: Evt<Models.ConnectivityStatus>; // Connection status
}
```

### IOrderEntryGateway

Handles all order-related operations.

```typescript
interface IOrderEntryGateway {
    OrderUpdate: Evt<Models.OrderStatusUpdate>; // Order status events
    ConnectChanged: Evt<Models.ConnectivityStatus>; // Connection status
    generateClientOrderId(): string;  // Generate unique order IDs
    cancelsByClientOrderId: boolean;  // Whether exchange uses client IDs for cancels
    sendOrder(order: Models.OrderStatusReport);
    cancelOrder(cancel: Models.OrderStatusReport);
    replaceOrder(replace: Models.OrderStatusReport);
    supportsCancelAllOpenOrders(): boolean;
    cancelAllOpenOrders(): Q.Promise<number>;
}
```

### IPositionGateway

Manages and reports account position information.

```typescript
interface IPositionGateway {
    PositionUpdate: Evt<Models.CurrencyPosition>; // Balance updates
}
```

### IExchangeDetailsGateway

Provides exchange-specific constants and properties.

```typescript
interface IExchangeDetailsGateway {
    hasSelfTradePrevention: boolean; // Whether exchange prevents self-trades
    exchange(): Models.Exchange;      // Exchange identifier
    makeFee(): number;                // Fee for makers
    takeFee(): number;                // Fee for takers
    name(): string;                   // Human-readable name
    minTickIncrement: number;         // Minimum price increment
}
```

Sources: [src/service/gateways/coinbase.ts:797-818](), [src/service/gateways/hitbtc.ts:584-606](), [src/service/gateways/bitfinex.ts:487-509](), [src/service/gateways/okcoin.ts:439-461](), [src/service/gateways/nullgw.ts:117-139]()

## Combined Gateway

The `CombinedGateway` class serves as a facade that brings together the four gateway interfaces, providing a unified access point for the trading system to interact with exchanges.

```mermaid
flowchart TD
    TradingEngine["Trading Engine"]
    CG["CombinedGateway"]
    MDG["IMarketDataGateway"]
    OEG["IOrderEntryGateway"]
    PG["IPositionGateway"]
    EDG["IExchangeDetailsGateway"]
    Exchange["Exchange API"]
    
    TradingEngine <--> CG
    
    CG --> MDG
    CG --> OEG
    CG --> PG
    CG --> EDG
    
    MDG <-- "Market Data" --> Exchange
    OEG <-- "Orders" --> Exchange
    PG <-- "Positions" --> Exchange
    
    classDef primary fill:#f9f,stroke:#333,stroke-width:1px
    class CG,MDG,OEG,PG,EDG primary
```

Each exchange implementation follows the factory pattern, with a create function (e.g., `createCoinbase`, `createHitBtc`) that:
1. Reads configuration parameters
2. Initializes API clients
3. Creates the appropriate gateway components
4. Returns a combined gateway instance

Sources: [src/service/gateways/coinbase.ts:828-870](), [src/service/gateways/hitbtc.ts:616-658](), [src/service/gateways/bitfinex.ts:519-558](), [src/service/gateways/okcoin.ts:474-495]()

## Supported Exchanges

Tribeca currently supports the following exchanges:

| Exchange | Market Data Method | Order Entry Method | Authentication |
|----------|-------------------|-------------------|----------------|
| Coinbase | WebSocket API     | REST API          | API Key, Secret, Passphrase |
| HitBTC   | WebSocket API     | WebSocket API     | API Key, Secret |
| Bitfinex | REST API          | REST API          | API Key, Secret |
| OkCoin   | WebSocket API     | WebSocket API     | API Key, Secret Key |
| Null (test) | Simulated      | Simulated        | None           |

### Exchange-Specific Implementations

#### Coinbase

The Coinbase implementation uses WebSocket for market data and REST for order operations.

Key components:
- `CoinbaseOrderBook`: Manages the order book state
- `CoinbaseMarketDataGateway`: Processes market data from WebSocket
- `CoinbaseOrderEntryGateway`: Sends orders via REST API
- `CoinbasePositionGateway`: Retrieves account balances

Market data is handled through a WebSocket connection, which receives updates for order book and trade information. The system maintains a local order book that is updated based on these messages.

Sources: [src/service/gateways/coinbase.ts:363-468](), [src/service/gateways/coinbase.ts:481-762](), [src/service/gateways/coinbase.ts:765-793]()

#### HitBTC

HitBTC integration uses WebSocket for both market data and order operations.

Key components:
- `HitBtcMarketDataGateway`: Processes market data from WebSocket
- `HitBtcOrderEntryGateway`: Sends orders via WebSocket
- `HitBtcPositionGateway`: Retrieves account balances via REST

The HitBTC gateway authenticates WebSocket connections for order operations using a signature-based mechanism.

Sources: [src/service/gateways/hitbtc.ts:169-290](), [src/service/gateways/hitbtc.ts:293-513](), [src/service/gateways/hitbtc.ts:522-581]()

#### Bitfinex

Bitfinex implementation uses REST API for all operations.

Key components:
- `BitfinexMarketDataGateway`: Polls market data via REST
- `BitfinexOrderEntryGateway`: Sends orders via REST
- `BitfinexPositionGateway`: Retrieves account balances
- `BitfinexHttp`: Common HTTP client with authentication

The Bitfinex gateway includes rate limiting via the `RateLimitMonitor` to prevent exceeding API limits.

Sources: [src/service/gateways/bitfinex.ts:72-132](), [src/service/gateways/bitfinex.ts:201-336](), [src/service/gateways/bitfinex.ts:465-485](), [src/service/gateways/bitfinex.ts:364-456]()

#### OkCoin

OkCoin uses WebSocket for market data and order operations.

Key components:
- `OkCoinWebsocket`: Manages WebSocket connection
- `OkCoinMarketDataGateway`: Processes market data
- `OkCoinOrderEntryGateway`: Sends orders
- `OkCoinPositionGateway`: Retrieves account balances via REST
- `OkCoinMessageSigner`: Signs API requests

Sources: [src/service/gateways/okcoin.ts:77-138](), [src/service/gateways/okcoin.ts:140-187](), [src/service/gateways/okcoin.ts:190-333](), [src/service/gateways/okcoin.ts:404-437]()

#### Null Gateway

The Null Gateway provides a simulated exchange for testing purposes.

Key components:
- `NullOrderGateway`: Simulates order operations
- `NullPositionGateway`: Simulates position updates
- `NullMarketDataGateway`: Generates fake market data
- `NullGatewayDetails`: Provides exchange details

Sources: [src/service/gateways/nullgw.ts:13-74](), [src/service/gateways/nullgw.ts:76-83](), [src/service/gateways/nullgw.ts:85-115](), [src/service/gateways/nullgw.ts:117-139]()

## Data Flow in Exchange Integration

The following diagram illustrates how data flows through the exchange gateway layer:

```mermaid
sequenceDiagram
    participant TE as "Trading Engine"
    participant CG as "CombinedGateway"
    participant MDG as "Market Data Gateway"
    participant OEG as "Order Entry Gateway"
    participant PG as "Position Gateway"
    participant EX as "Exchange API"
    
    EX ->> MDG: Market data updates
    MDG ->> CG: Processed market data
    CG ->> TE: Market data events
    
    TE ->> CG: Send order request
    CG ->> OEG: Forward order request
    OEG ->> EX: Submit order to exchange
    EX ->> OEG: Order acknowledgment
    OEG ->> CG: Order status update
    CG ->> TE: Order update event
    
    EX ->> OEG: Trade execution notification
    OEG ->> CG: Trade update
    CG ->> TE: Trade event
    
    CG ->> PG: Request position update
    PG ->> EX: Query account balances
    EX ->> PG: Account balance data
    PG ->> CG: Position update
    CG ->> TE: Position event
```

Sources: [src/service/gateways/coinbase.ts:363-468](), [src/service/gateways/coinbase.ts:481-762](), [src/service/gateways/coinbase.ts:765-793]()

## Common Gateway Implementation Patterns

Despite different exchange APIs, the gateway implementations follow common patterns:

### Market Data Processing

1. Connect to exchange data source (WebSocket or REST)
2. Parse incoming data into standardized format
3. Maintain local order book state (where applicable)
4. Emit events when market data changes

### Order Management

1. Convert internal order model to exchange-specific format
2. Send order to exchange
3. Track order status based on exchange notifications
4. Emit events for order updates

### Position Management

1. Periodically query exchange for account balances
2. Convert exchange-specific position format to internal model
3. Emit events when positions change

### Authentication

Each exchange requires different authentication mechanisms:

| Exchange | Authentication Method |
|----------|----------------------|
| Coinbase | API Key, Secret, Passphrase |
| HitBTC   | API Key, HMAC-SHA512 signature |
| Bitfinex | API Key, HMAC-SHA384 signature |
| OkCoin   | API Key, MD5 signature |

Sources: [src/service/gateways/coinbase.ts:851-853](), [src/service/gateways/hitbtc.ts:440-451](), [src/service/gateways/bitfinex.ts:398-400](), [src/service/gateways/okcoin.ts:359-367]()

## Exchange Configuration

Exchange integration requires configuration parameters for:
- API endpoints (WebSocket URLs, REST URLs)
- Authentication credentials
- Trading pairs
- Order routing destinations

These are loaded from the configuration system and provided to the exchange factory functions.

## Error Handling and Reconnection

Exchange gateways implement error handling and reconnection logic:
- Connection status monitoring
- Message sequence validation
- Order acknowledgment tracking
- Retry logic for transient errors

Example from Coinbase gateway:
```typescript
if (msg === "You have exceeded your request rate of 5 r/s." || msg === "BadRequest") {
    this._timeProvider.setTimeout(() => this.cancelOrder(cancel), moment.duration(500));
}
```

Sources: [src/service/gateways/coinbase.ts:534-536]()

## Adding New Exchange Support

To add a new exchange, you must implement:
1. Market Data Gateway
2. Order Entry Gateway
3. Position Gateway
4. Exchange Details Gateway
5. Factory function that creates and returns a Combined Gateway

The implementation must handle:
- Exchange-specific authentication
- Exchange-specific API formats and protocols
- Mapping between internal models and exchange formats
- Connection management and error handling

Each gateway must emit events according to the interface specifications to ensure proper integration with the rest of the system.

---

