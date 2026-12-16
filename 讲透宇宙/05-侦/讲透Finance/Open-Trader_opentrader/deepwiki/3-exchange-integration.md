<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 3 Exchange Integration · fetched 2026-11-12 -->

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges.sample.json5](exchanges.sample.json5)
- [packages/backtesting/src/exchange/memory-exchange.ts](packages/backtesting/src/exchange/memory-exchange.ts)
- [packages/exchanges/eslint.config.js](packages/exchanges/eslint.config.js)
- [packages/exchanges/src/cache.ts](packages/exchanges/src/cache.ts)
- [packages/exchanges/src/client/cache/providers/memory-cache.provider.ts](packages/exchanges/src/client/cache/providers/memory-cache.provider.ts)
- [packages/exchanges/src/client/constants.ts](packages/exchanges/src/client/constants.ts)
- [packages/exchanges/src/client/index.ts](packages/exchanges/src/client/index.ts)
- [packages/exchanges/src/exchange.provider.ts](packages/exchanges/src/exchange.provider.ts)
- [packages/exchanges/src/exchanges/ccxt/exchange.ts](packages/exchanges/src/exchanges/ccxt/exchange.ts)
- [packages/exchanges/src/exchanges/ccxt/factory.ts](packages/exchanges/src/exchanges/ccxt/factory.ts)
- [packages/exchanges/src/exchanges/ccxt/normalize.ts](packages/exchanges/src/exchanges/ccxt/normalize.ts)
- [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts](packages/exchanges/src/exchanges/ccxt/paper-exchange.ts)
- [packages/exchanges/src/exchanges/index.ts](packages/exchanges/src/exchanges/index.ts)
- [packages/exchanges/src/index.ts](packages/exchanges/src/index.ts)
- [packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts](packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts)
- [packages/exchanges/src/types/exchange-credentials.interface.ts](packages/exchanges/src/types/exchange-credentials.interface.ts)
- [packages/exchanges/src/types/exchange.interface.ts](packages/exchanges/src/types/exchange.interface.ts)
- [packages/exchanges/src/types/index.ts](packages/exchanges/src/types/index.ts)
- [packages/exchanges/src/types/normalize.interface.ts](packages/exchanges/src/types/normalize.interface.ts)
- [packages/exchanges/src/utils/next/fetcher.ts](packages/exchanges/src/utils/next/fetcher.ts)
- [packages/exchanges/tsconfig.json](packages/exchanges/tsconfig.json)
- [packages/types/src/common/enums.ts](packages/types/src/common/enums.ts)
- [packages/types/src/exchange/index.ts](packages/types/src/exchange/index.ts)
- [packages/types/src/exchange/market-data/get-orderbook.ts](packages/types/src/exchange/market-data/get-orderbook.ts)
- [packages/types/src/exchange/market-data/get-ticker.ts](packages/types/src/exchange/market-data/get-ticker.ts)
- [packages/types/src/exchange/trade/place-market-order.ts](packages/types/src/exchange/trade/place-market-order.ts)
- [packages/types/src/exchange/trade/place-order.ts](packages/types/src/exchange/trade/place-order.ts)

</details>



This page documents how OpenTrader connects to and interacts with cryptocurrency exchanges. The exchange integration layer provides a unified interface for trading operations, market data retrieval, and account management across different exchanges. For specific details on implementing trading strategies using exchange data, see [Trading Strategies](#2.2), and for information about the market data pipeline, see [Market Data Pipeline](#4).

## Architecture Overview

The exchange integration system is built around a core interface (`IExchange`) with multiple implementations for different scenarios (real trading, paper trading, and backtesting). An `ExchangeProvider` manages instances of these exchanges to optimize resource usage.

```mermaid
classDiagram
    class IExchange {
        <<interface>>
        +isPaper: boolean
        +exchangeCode: ExchangeCode
        +destroy() Promise~void~
        +accountAssets() Promise~IAccountAsset[]~
        +placeOrder() Promise~IPlaceOrderResponse~
        +placeLimitOrder() Promise~IPlaceLimitOrderResponse~
        +placeMarketOrder() Promise~IPlaceMarketOrderResponse~
    }

    class CCXTExchange {
        +isPaper: boolean
        +exchangeCode: ExchangeCode
        +ccxt: Exchange
        +constructor(exchangeCode, credentials)
    }

    class PaperExchange {
        +isPaper: boolean
        +constructor(exchangeCode)
        -match() Promise~void~
    }

    class MemoryExchange {
        +ccxt: any
        +exchangeCode: ExchangeCode
        +isPaper: boolean
        +constructor(marketSimulator)
    }

    class ExchangeProvider {
        -privateExchanges: Map
        -publicExchanges: Map
        +fromAccount(exchangeAccount) IExchange
        +fromCode(exchangeCode) IExchange
        +removeByAccountId(id) void
    }

    IExchange <|.. CCXTExchange
    IExchange <|.. MemoryExchange
    CCXTExchange <|-- PaperExchange
    ExchangeProvider ..> IExchange : "creates & manages"
```

Sources: [packages/exchanges/src/types/exchange.interface.ts](), [packages/exchanges/src/exchanges/ccxt/exchange.ts](), [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts](), [packages/backtesting/src/exchange/memory-exchange.ts](), [packages/exchanges/src/exchange.provider.ts]()

## Exchange Interface

The `IExchange` interface defines the standard methods for interacting with cryptocurrency exchanges. This allows the trading engine to work with different exchange implementations interchangeably.

Key methods include:
- Account operations: `accountAssets()`
- Order placement: `placeOrder()`, `placeLimitOrder()`, `placeMarketOrder()`, `placeStopOrder()`
- Order management: `getLimitOrder()`, `cancelLimitOrder()`, `getOpenOrders()`, `getClosedOrders()`
- Market data: `getTicker()`, `getMarketPrice()`, `getCandlesticks()`, `getSymbol()`, `getSymbols()`
- WebSocket streams: `watchOrders()`, `watchCandles()`, `watchTrades()`, `watchOrderbook()`, `watchTicker()`

Sources: [packages/exchanges/src/types/exchange.interface.ts:36-65]()

## Exchange Implementations

### CCXTExchange

The primary exchange implementation that uses the CCXT library to communicate with real cryptocurrency exchanges. CCXT provides a unified interface to interact with multiple exchanges through a single API.

```mermaid
flowchart LR
    subgraph ExchangeIntegration ["OpenTrader Exchange Integration"]
        CCXTExchange["CCXTExchange"]
        normalize["normalize functions"]
    end

    subgraph CCXT ["CCXT Library"]
        ccxtExchange["Exchange class (e.g., okx, binance)"]
        ccxtMethods["API methods"]
    end
    
    subgraph Exchange ["Crypto Exchange"]
        api["REST/WebSocket API"]
    end

    CCXTExchange -->|"instantiates"| ccxtExchange
    CCXTExchange -->|"transforms data with"| normalize
    ccxtExchange -->|"calls"| ccxtMethods
    ccxtMethods -->|"communicates with"| api
```

Key features:
- Creates and configures a CCXT Pro instance for the specified exchange
- Maps internal request formats to CCXT parameters
- Normalizes CCXT responses back to internal data structures
- Handles authentication with exchange credentials
- Supports sandbox/testnet modes

Sources: [packages/exchanges/src/exchanges/ccxt/exchange.ts:60-255](), [packages/exchanges/src/exchanges/ccxt/normalize.ts]()

### PaperExchange

The paper trading exchange extends CCXTExchange to provide simulated trading. It uses real market data from the exchange but simulates order execution without using real funds.

Key features:
- Stores simulated orders and assets in the database
- Implements an order matching engine to simulate fills based on real market prices
- Emits order updates via WebSocket similar to real exchanges
- Useful for testing strategies without financial risk

Paper trading simulates limit order execution by watching real market data and triggering fills when price conditions are met:

```mermaid
sequenceDiagram
    participant User as "Trading Engine"
    participant Paper as "PaperExchange"
    participant CCXT as "CCXT (Market Data)"
    participant DB as "Database"
    
    User->>Paper: placeLimitOrder()
    Paper->>DB: Create order record
    Paper->>User: Return order ID
    
    loop Order matching
        Paper->>CCXT: watchTickers()
        CCXT-->>Paper: Real-time price updates
        
        alt Price conditions met
            Paper->>DB: Update order status to filled
            Paper->>User: Emit order update
        end
    end
```

Sources: [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts:50-379]()

### MemoryExchange

A lightweight exchange implementation used specifically for backtesting. It provides minimal implementations of the exchange interface methods, focusing only on what's needed during backtesting.

Sources: [packages/backtesting/src/exchange/memory-exchange.ts:35-212]()

## Exchange Provider

The `ExchangeProvider` class manages exchange instances, creating and caching them as needed to avoid unnecessary duplication and improve performance.

```mermaid
flowchart TD
    subgraph Trading ["Trading Engine"]
        bot["Bot"]
        trades["Smart Trades"]
    end
    
    subgraph Provider ["ExchangeProvider"]
        fromAccount["fromAccount()"]
        fromCode["fromCode()"]
        privateCache["privateExchanges cache"]
        publicCache["publicExchanges cache"]
    end
    
    subgraph Exchanges ["Exchange Implementations"]
        ccxt["CCXTExchange"]
        paper["PaperExchange"]
    end
    
    bot -->|"uses"| fromAccount
    trades -->|"uses"| fromAccount
    
    fromAccount -->|"checks"| privateCache
    fromCode -->|"checks"| publicCache
    
    privateCache -->|"returns cached or creates"| ccxt
    privateCache -->|"returns cached or creates"| paper
    publicCache -->|"returns cached or creates"| ccxt
```

Key features:
- `fromAccount()`: Gets or creates an exchange instance for a specific exchange account with credentials
- `fromCode()`: Gets or creates a public-only exchange instance for general market data
- `removeByAccountId()`: Cleans up and removes exchange instances when no longer needed
- Caches instances to prevent excessive object creation and API connections

Sources: [packages/exchanges/src/exchange.provider.ts:31-107]()

## Data Normalization

A key component of the exchange integration is the normalization system that translates between CCXT's data formats and OpenTrader's internal data structures.

```mermaid
flowchart LR
    subgraph InternalSystem ["OpenTrader Internal Types"]
        iRequest["IPlaceOrderRequest"]
        iResponse["IPlaceOrderResponse"]
    end
    
    subgraph NormalizeModule ["normalize functions"]
        requestNormalizer["normalize.placeOrder.request()"]
        responseNormalizer["normalize.placeOrder.response()"]
    end
    
    subgraph CCXT ["CCXT Types"]
        ccxtParams["CCXT Parameters Array"]
        ccxtResponse["CCXT Order Object"]
    end
    
    iRequest -->|"transforms to"| requestNormalizer
    requestNormalizer -->|"outputs"| ccxtParams
    ccxtResponse -->|"transforms to"| responseNormalizer
    responseNormalizer -->|"outputs"| iResponse
```

The normalization module provides functions for:
- Transforming internal request objects to CCXT parameter arrays
- Converting CCXT response objects to internal response types
- Standardizing data structures across different exchanges
- Handling exchange-specific quirks in a central location

Sources: [packages/exchanges/src/exchanges/ccxt/normalize.ts:7-298](), [packages/exchanges/src/types/normalize.interface.ts:37-134]()

## Supported Exchanges

OpenTrader currently supports the following cryptocurrency exchanges:

| Exchange Code | Exchange Name | Implementation |
|---------------|---------------|----------------|
| OKX | OKX | CCXTExchange |
| BYBIT | Bybit | CCXTExchange |
| BITGET | Bitget | CCXTExchange |
| BINANCE | Binance | CCXTExchange |
| KRAKEN | Kraken | CCXTExchange |
| COINBASE | Coinbase | CCXTExchange |
| GATEIO | Gate.io | CCXTExchange |

Sources: [packages/exchanges/src/exchanges/index.ts:5-13](), [packages/types/src/common/enums.ts:15-26]()

## Market Data Caching

To optimize performance and reduce API calls, the exchange integration implements a caching system for market data:

```mermaid
flowchart TD
    subgraph Exchange ["Exchange Class"]
        loadMarkets["loadMarkets()"]
        getSymbols["getSymbols()"]
    end
    
    subgraph CacheSystem ["Cache System"]
        provider["CacheProvider"]
        getMarkets["getMarkets()"]
        cacheMarkets["cacheMarkets()"]
    end
    
    subgraph Storage ["Storage Options"]
        memory["MemoryCacheProvider"]
        prisma["PrismaCacheProvider"]
    end
    
    loadMarkets -->|"calls"| getMarkets
    getSymbols -->|"uses cached data from"| loadMarkets
    
    getMarkets -->|"checks cache"| memory
    
    alt "Cache miss"
        getMarkets -->|"fetches from exchange"| exchange["CCXT Exchange"]
        exchange -->|"returns"| markets["Market Data"]
        markets -->|"stored by"| cacheMarkets
        cacheMarkets -->|"saves to"| memory
    end
```

Key features:
- In-memory caching of market data to reduce API calls
- Optional persistent caching with database storage
- Configurable cache providers (Memory or Prisma)
- Significant performance improvements for frequently accessed data

Sources: [packages/exchanges/src/client/cache/providers/memory-cache.provider.ts](), [packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts]()

## Exchange Account Configuration

Exchange accounts require the following configuration:

```json
{
  "name": "Exchange Account Name",
  "apiKey": "YOUR_API_KEY",
  "secretKey": "YOUR_SECRET_KEY",
  "password": "YOUR_PASSWORD", // Required for some exchanges like OKX
  "exchangeCode": "OKX", // Exchange identifier
  "isDemoAccount": false, // Use exchange's sandbox/testnet
  "isPaperAccount": false // Use internal paper trading simulation
}
```

Sources: [packages/exchanges/src/types/exchange-credentials.interface.ts](), [exchanges.sample.json5]()

## Data Flow in Exchange Operations

The following diagram illustrates the typical data flow for an exchange operation (e.g., placing an order):

```mermaid
sequenceDiagram
    participant Trading as "Trading Engine"
    participant Provider as "ExchangeProvider"
    participant Exchange as "Exchange Instance"
    participant Normalize as "Normalize Functions"
    participant CCXT as "CCXT Library"
    participant API as "Exchange API"

    Trading->>Provider: Get exchange instance
    Provider-->>Trading: Return exchange instance
    
    Trading->>Exchange: placeOrder(params)
    Exchange->>Normalize: normalize.placeOrder.request(params)
    Normalize-->>Exchange: Normalized parameters
    
    Exchange->>CCXT: createOrder(...args)
    CCXT->>API: HTTP/WS API request
    API-->>CCXT: Response
    
    CCXT-->>Exchange: Order data
    Exchange->>Normalize: normalize.placeOrder.response(data)
    Normalize-->>Exchange: Normalized response
    Exchange-->>Trading: Order response
```

Sources: [packages/exchanges/src/exchanges/ccxt/exchange.ts:112-117](), [packages/exchanges/src/exchanges/ccxt/normalize.ts:40-56]()

## Method Reference Table

The following table lists key methods available on exchange implementations:

| Method | Description | Parameter Example | Response Example |
|--------|-------------|-------------------|------------------|
| `accountAssets()` | Retrieves account balances | N/A | `[{ currency: 'BTC', balance: 0.1, availableBalance: 0.1 }]` |
| `placeOrder()` | Places a market or limit order | `{ symbol: 'BTC/USDT', side: 'buy', quantity: 0.1, type: 'limit', price: 50000 }` | `{ orderId: '1234' }` |
| `placeLimitOrder()` | Places a limit order | `{ symbol: 'BTC/USDT', side: 'buy', quantity: 0.1, price: 50000 }` | `{ orderId: '1234' }` |
| `placeMarketOrder()` | Places a market order | `{ symbol: 'BTC/USDT', side: 'buy', quantity: 0.1 }` | `{ orderId: '1234' }` |
| `cancelLimitOrder()` | Cancels a limit order | `{ orderId: '1234', symbol: 'BTC/USDT' }` | `{ orderId: '1234' }` |
| `getOpenOrders()` | Retrieves open orders | `{ symbol: 'BTC/USDT' }` | `[{ exchangeOrderId: '1234', side: 'buy', ... }]` |
| `getMarketPrice()` | Gets current market price | `{ symbol: 'BTC/USDT' }` | `{ symbol: 'BTC/USDT', price: 50000 }` |
| `getCandlesticks()` | Retrieves candlestick data | `{ symbol: 'BTC/USDT', bar: '1h', limit: 100 }` | `[{ timestamp: 1234, open: 50000, ... }]` |
| `watchOrderbook()` | Streams orderbook data | `'BTC/USDT'` | `{ bids: [...], asks: [...] }` |

Sources: [packages/exchanges/src/types/exchange.interface.ts:36-65](), [packages/types/src/exchange/index.ts]()

## Usage Examples

### Creating an Exchange Instance

```typescript
// From an exchange account (authenticated)
const exchange = exchangeProvider.fromAccount(exchangeAccount);

// Public-only instance
const publicExchange = exchangeProvider.fromCode(ExchangeCode.BINANCE);
```

### Placing Orders

```typescript
// Limit order
const limitOrderResult = await exchange.placeLimitOrder({
  symbol: 'BTC/USDT',
  side: OrderSide.Buy,
  quantity: 0.01,
  price: 50000,
});

// Market order
const marketOrderResult = await exchange.placeMarketOrder({
  symbol: 'BTC/USDT',
  side: OrderSide.Buy,
  quantity: 0.01,
});
```

### Getting Market Data

```typescript
// Get current price
const price = await exchange.getMarketPrice({ symbol: 'BTC/USDT' });

// Get candlestick data
const candles = await exchange.getCandlesticks({
  symbol: 'BTC/USDT',
  bar: BarSize.ONE_HOUR,
  limit: 100,
});
```

## Related Documentation

- For specific exchange interface implementations, see [Exchange Interface](#3.1)
- For exchange account management, see [Account Management](#3.3)
- For market data pipeline built on top of exchange integration, see [Market Data Pipeline](#4)
- For trading strategy implementation using exchange integrations, see [Trading Strategies](#2.2)

---

