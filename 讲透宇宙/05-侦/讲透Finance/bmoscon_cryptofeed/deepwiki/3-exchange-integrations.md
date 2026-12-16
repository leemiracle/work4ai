<!-- source: DeepWiki mcp.deepwiki.com · repo bmoscon/cryptofeed · page 3 Exchange Integrations · fetched 2026-11-12 -->

# Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [README.md](README.md)
- [cryptofeed/exchanges/ascendex.py](cryptofeed/exchanges/ascendex.py)
- [cryptofeed/exchanges/bequant.py](cryptofeed/exchanges/bequant.py)
- [cryptofeed/exchanges/binance.py](cryptofeed/exchanges/binance.py)
- [cryptofeed/exchanges/binance_delivery.py](cryptofeed/exchanges/binance_delivery.py)
- [cryptofeed/exchanges/binance_futures.py](cryptofeed/exchanges/binance_futures.py)
- [cryptofeed/exchanges/binance_us.py](cryptofeed/exchanges/binance_us.py)
- [cryptofeed/exchanges/bybit.py](cryptofeed/exchanges/bybit.py)
- [cryptofeed/exchanges/gateio.py](cryptofeed/exchanges/gateio.py)
- [cryptofeed/exchanges/hitbtc.py](cryptofeed/exchanges/hitbtc.py)
- [cryptofeed/exchanges/huobi.py](cryptofeed/exchanges/huobi.py)
- [cryptofeed/exchanges/kraken.py](cryptofeed/exchanges/kraken.py)
- [cryptofeed/exchanges/kucoin.py](cryptofeed/exchanges/kucoin.py)
- [cryptofeed/exchanges/phemex.py](cryptofeed/exchanges/phemex.py)
- [examples/demo_binance_authenticated.py](examples/demo_binance_authenticated.py)
- [setup.py](setup.py)

</details>



This page provides an overview of how Cryptofeed integrates with various cryptocurrency exchanges. Exchange integrations are a core component of Cryptofeed, allowing the library to normalize data from different exchanges into a consistent format that can be consumed by client applications. For information on specific exchange implementations, see the respective pages for [Binance Integration](#3.1), [OKX Integration](#3.2), and [Other Major Exchanges](#3.3). For details on working with exchange REST APIs, see [Working with Exchange REST APIs](#3.4).

## Exchange Integration Architecture

Cryptofeed uses an inheritance-based architecture for exchange implementations. All exchange classes inherit from a common `Feed` base class that provides the core functionality, while exchange-specific implementations handle the unique aspects of each exchange's API.

```mermaid
classDiagram
    class Feed {
        +id: str
        +websocket_endpoints: list
        +rest_endpoints: list
        +websocket_channels: dict
        +subscribe()
        +message_handler()
        +book_callback()
        +_reset()
    }
    
    class Binance {
        +id: "BINANCE"
        +websocket_endpoints
        +rest_endpoints
        +_trade()
        +_book()
        +_ticker()
        +_funding()
    }
    
    class BinanceFutures {
        +id: "BINANCE_FUTURES"
        +_account_update()
        +_order_update()
    }
    
    class Bybit {
        +id: "BYBIT"
        +_trade()
        +_book()
        +_liquidation()
        +_order()
    }
    
    class Kraken {
        +id: "KRAKEN"
        +_trade()
        +_book()
        +_candle()
    }
    
    Feed <|-- Binance
    Feed <|-- Bybit
    Feed <|-- Kraken
    Feed <|-- OtherExchanges
    Binance <|-- BinanceFutures
    Binance <|-- BinanceDelivery
    Binance <|-- BinanceUS
```

Sources: [cryptofeed/exchanges/binance.py:30-542](cryptofeed/exchanges/binance.py:30-542), [cryptofeed/exchanges/binance_futures.py:22-274](cryptofeed/exchanges/binance_futures.py:22-274), [cryptofeed/exchanges/binance_delivery.py:22-229](cryptofeed/exchanges/binance_delivery.py:22-229), [cryptofeed/exchanges/bybit.py:27-619](cryptofeed/exchanges/bybit.py:27-619)

## Common Exchange Components

Each exchange implementation in Cryptofeed shares several common components:

| Component | Description | Example |
|-----------|-------------|---------|
| Exchange ID | A unique identifier for the exchange | `BINANCE`, `BYBIT`, `KRAKEN` |
| Websocket Endpoints | Connection endpoints for real-time data | `wss://stream.binance.com:9443` |
| REST Endpoints | HTTP endpoints for supplementary data | `https://api.binance.com` |
| Channel Mapping | Maps standardized channel names to exchange-specific channels | `L2_BOOK: 'depth'` |
| Message Handlers | Methods to process exchange-specific messages | `_trade()`, `_book()`, `_ticker()` |
| Symbol Normalization | Convert exchange symbols to standardized format | `BTC-USDT` |

Sources: [cryptofeed/exchanges/binance.py:30-46](cryptofeed/exchanges/binance.py:30-46), [cryptofeed/exchanges/bybit.py:27-51](cryptofeed/exchanges/bybit.py:27-51), [cryptofeed/exchanges/kraken.py:26-40](cryptofeed/exchanges/kraken.py:26-40)

## Exchange Data Flow

The following diagram illustrates how data flows through the Cryptofeed exchange integration layer:

```mermaid
flowchart TD
    Exchange["Exchange WebSocket API"] -->|Raw Messages| MessageHandler["message_handler()"]
    MessageHandler -->|Parse Message Type| Router{"Message Type Router"}
    Router -->|Book Update| BookHandler["_book()"]
    Router -->|Trade| TradeHandler["_trade()"]
    Router -->|Ticker| TickerHandler["_ticker()"]
    Router -->|Funding| FundingHandler["_funding()"]
    Router -->|Candles| CandleHandler["_candle()"]
    Router -->|Liquidations| LiquidationHandler["_liquidations()"]
    BookHandler -->|Create OrderBook Object| NormalizedData["Normalized Data Objects"]
    TradeHandler -->|Create Trade Object| NormalizedData
    TickerHandler -->|Create Ticker Object| NormalizedData
    FundingHandler -->|Create Funding Object| NormalizedData
    CandleHandler -->|Create Candle Object| NormalizedData
    LiquidationHandler -->|Create Liquidation Object| NormalizedData
    NormalizedData -->|Invoke| Callbacks["User Callbacks"]
```

Sources: [cryptofeed/exchanges/binance.py:171-252](cryptofeed/exchanges/binance.py:171-252), [cryptofeed/exchanges/binance.py:498-530](cryptofeed/exchanges/binance.py:498-530), [cryptofeed/exchanges/bybit.py:295-345](cryptofeed/exchanges/bybit.py:295-345)

## Supported Exchanges

Cryptofeed supports a wide range of cryptocurrency exchanges. Here is a list of major supported exchanges:

| Exchange | Spot | Futures | Perpetual | Authenticated Channels |
|----------|------|---------|-----------|------------------------|
| Binance | ✓ | ✓ | ✓ | ✓ |
| BinanceUS | ✓ | | | ✓ |
| Bybit | ✓ | ✓ | ✓ | ✓ |
| Kraken | ✓ | ✓ | ✓ | ✓ |
| OKX | ✓ | ✓ | ✓ | ✓ |
| Coinbase | ✓ | | | ✓ |
| Bitfinex | ✓ | | ✓ | ✓ |
| dYdX | ✓ | | ✓ | ✓ |
| Huobi | ✓ | ✓ | ✓ | |
| KuCoin | ✓ | | | ✓ |
| Bequant | ✓ | | | ✓ |
| HitBTC | ✓ | | | ✓ |
| AscendEX | ✓ | ✓ | | |
| Phemex | ✓ | | ✓ | ✓ |
| Gate.io | ✓ | ✓ | | |

Sources: [README.md:9-49](README.md:9-49), [setup.py:56-61](setup.py:56-61)

## Common Exchange Features

Most exchanges support a standard set of data channels:

| Channel | Description | Example Message Handler |
|---------|-------------|-------------------------|
| L2_BOOK | Order book data with price levels | `_book()` |
| TRADES | Trade execution data | `_trade()` |
| TICKER | Current price information | `_ticker()` |
| FUNDING | Funding rate data for perpetuals | `_funding()` |
| CANDLES | OHLCV candlestick data | `_candle()` |
| LIQUIDATIONS | Liquidation events | `_liquidations()` |
| BALANCES | Account balance information | `_account_update()` |
| ORDER_INFO | Order status updates | `_order_update()` |

Sources: [cryptofeed/exchanges/binance.py:39-46](cryptofeed/exchanges/binance.py:39-46), [cryptofeed/exchanges/bybit.py:29-38](cryptofeed/exchanges/bybit.py:29-38)

## Exchange Implementation Details

### Configuration and Initialization

Exchange classes are initialized with several key parameters:

```python
def __init__(self, 
             symbols=None,            # Trading pairs to subscribe to
             channels=None,           # Data channels to subscribe to
             callbacks=None,          # Callback functions for data handling
             depth=None,              # Orderbook depth
             max_depth=None,          # Maximum depth to maintain
             timeout=5,               # Connection timeout in seconds
             config=None,             # Configuration object or path
             **kwargs):               # Exchange-specific parameters
```

Many exchanges support additional parameters:
- `candle_interval` - Timeframe for candle data
- `candle_closed_only` - Only return completed candles
- `sandbox` - Use testnet/sandbox environments

Sources: [cryptofeed/exchanges/binance.py:77-88](cryptofeed/exchanges/binance.py:77-88), [cryptofeed/exchanges/bybit.py:65-121](cryptofeed/exchanges/bybit.py:65-121)

### Symbol Normalization

Exchange implementations convert exchange-specific symbol formats to a standardized format:

```python
@classmethod
def _parse_symbol_data(cls, data: dict) -> Tuple[Dict, Dict]:
    ret = {}
    info = defaultdict(dict)
    for symbol in data['symbols']:
        # Symbol parsing logic
        s = Symbol(symbol['baseAsset'], symbol['quoteAsset'], type=stype, expiry_date=expiration)
        ret[s.normalized] = symbol['symbol']
        info['tick_size'][s.normalized] = symbol['filters'][0]['tickSize']
        info['instrument_type'][s.normalized] = stype
    return ret, info
```

This allows users to work with consistent symbol representations regardless of exchange.

Sources: [cryptofeed/exchanges/binance.py:54-75](cryptofeed/exchanges/binance.py:54-75), [cryptofeed/exchanges/bybit.py:74-120](cryptofeed/exchanges/bybit.py:74-120)

### Message Handling

Each exchange implements a `message_handler` method that processes incoming websocket messages:

```python
async def message_handler(self, msg: str, conn, timestamp: float):
    msg = json.loads(msg, parse_float=Decimal)
    
    # Route message to appropriate handler based on type
    if 'e' in msg:
        if msg['e'] == 'depthUpdate':
            await self._book(msg, pair, timestamp)
        elif msg['e'] == 'aggTrade':
            await self._trade(msg, timestamp)
        # Additional message types
    # Handle other message formats
```

Sources: [cryptofeed/exchanges/binance.py:498-530](cryptofeed/exchanges/binance.py:498-530), [cryptofeed/exchanges/bybit.py:212-249](cryptofeed/exchanges/bybit.py:212-249)

### Order Book Management

Order book updates require careful handling to maintain consistency:

1. Fetch initial snapshot from REST API
2. Track sequence numbers to ensure no updates are missed
3. Apply deltas to maintain the book state
4. Handle re-synchronization if updates are missed

```python
async def _book(self, msg: dict, pair: str, timestamp: float):
    # Check if we need to get an initial snapshot
    if pair not in self._l2_book:
        await self._snapshot(pair)
    
    # Validate sequence number
    skip_update = self._check_update_id(pair, msg)
    if skip_update:
        return
    
    # Process updates
    delta = {BID: [], ASK: []}
    for s, side in (('b', BID), ('a', ASK)):
        for update in msg[s]:
            price = Decimal(update[0])
            amount = Decimal(update[1])
            delta[side].append((price, amount))
            
            if amount == 0:
                if price in self._l2_book[pair].book[side]:
                    del self._l2_book[pair].book[side][price]
            else:
                self._l2_book[pair].book[side][price] = amount
    
    # Invoke callback with updated book
    await self.book_callback(L2_BOOK, self._l2_book[pair], timestamp, delta=delta, raw=msg)
```

Sources: [cryptofeed/exchanges/binance.py:274-337](cryptofeed/exchanges/binance.py:274-337), [cryptofeed/exchanges/bybit.py:336-405](cryptofeed/exchanges/bybit.py:336-405)

### Authentication

Exchanges that support private data channels (BALANCES, ORDER_INFO, etc.) require authentication:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Feed as "Feed Instance"
    participant Exchange as "Exchange API"
    
    App->>Feed: Create with API key & secret
    Feed->>Exchange: Generate auth token
    Exchange->>Feed: Return token
    Feed->>Exchange: Connect with token
    Exchange->>Feed: Private channel data
    Feed->>App: Callback with normalized data
    
    loop Token Refresh
        Feed->>Exchange: Refresh token periodically
        Exchange->>Feed: Return new token
    end
```

Sources: [cryptofeed/exchanges/binance.py:151-169](cryptofeed/exchanges/binance.py:151-169), [cryptofeed/exchanges/bybit.py:607-618](cryptofeed/exchanges/bybit.py:607-618)

## Exchange-Specific Considerations

Different exchanges have unique characteristics that require special handling:

### Binance
- Connection limits (200 pairs per connection)
- Multiple exchange variants (Spot, Futures, Delivery, US)
- Websocket streams combined with stream name prefixes

Sources: [cryptofeed/exchanges/binance.py:90-146](cryptofeed/exchanges/binance.py:90-146), [cryptofeed/exchanges/binance_futures.py:22-59](cryptofeed/exchanges/binance_futures.py:22-59)

### Bybit
- Different endpoints for different markets (linear, spot)
- Ticker data provides combined information for multiple channels
- Tickers store snapshots and update with deltas

Sources: [cryptofeed/exchanges/bybit.py:41-44](cryptofeed/exchanges/bybit.py:41-44), [cryptofeed/exchanges/bybit.py:445-496](cryptofeed/exchanges/bybit.py:445-496)

### KuCoin
- Requires a REST call to obtain a websocket token
- Maximum of 300 symbols per connection and 100 per subscription

Sources: [cryptofeed/exchanges/kucoin.py:58-66](cryptofeed/exchanges/kucoin.py:58-66), [cryptofeed/exchanges/kucoin.py:284-291](cryptofeed/exchanges/kucoin.py:284-291)

### Kraken
- Supports checksum validation for order books
- Uses channel name from message for routing

Sources: [cryptofeed/exchanges/kraken.py:159-161](cryptofeed/exchanges/kraken.py:159-161), [cryptofeed/exchanges/kraken.py:199-224](cryptofeed/exchanges/kraken.py:199-224)

## Common Integration Patterns

Several patterns are common across exchange implementations:

### 1. Exchange and Channel Mapping

Standard channel types (TRADES, L2_BOOK, etc.) are mapped to exchange-specific channel names:

```python
websocket_channels = {
    L2_BOOK: 'depth',
    TRADES: 'trade',
    TICKER: 'ticker',
    CANDLES: 'kline',
    FUNDING: 'funding',
    LIQUIDATIONS: 'liquidation'
}
```

Sources: [cryptofeed/exchanges/binance.py:39-46](cryptofeed/exchanges/binance.py:39-46), [cryptofeed/exchanges/bybit.py:29-38](cryptofeed/exchanges/bybit.py:29-38)

### 2. REST Fallbacks

Many exchanges use REST API calls to supplement websocket data:
- Initial order book snapshots
- Symbol information
- Authentication tokens

Sources: [cryptofeed/exchanges/binance.py:274-290](cryptofeed/exchanges/binance.py:274-290), [cryptofeed/exchanges/kucoin.py:182-194](cryptofeed/exchanges/kucoin.py:182-194)

### 3. Connection Management

Exchanges implement connection management strategies:
- Reconnection on failure
- Rate limiting
- Multiple connections for large subscriptions
- Ping/pong heartbeats

Sources: [cryptofeed/exchanges/binance.py:90-146](cryptofeed/exchanges/binance.py:90-146), [cryptofeed/exchanges/binance.py:151-169](cryptofeed/exchanges/binance.py:151-169)

### 4. Data Normalization

All exchanges convert their native data formats to standardized Cryptofeed types:

```python
t = Trade(
    self.id,
    self.exchange_symbol_to_std_symbol(msg['s']),
    SELL if msg['m'] else BUY,
    Decimal(msg['q']),
    Decimal(msg['p']),
    self.timestamp_normalize(msg['T']),
    id=str(msg['a']),
    raw=msg
)
await self.callback(TRADES, t, timestamp)
```

Sources: [cryptofeed/exchanges/binance.py:187-195](cryptofeed/exchanges/binance.py:187-195), [cryptofeed/exchanges/bybit.py:324-334](cryptofeed/exchanges/bybit.py:324-334)

## Adding a New Exchange

To integrate a new exchange, you need to:

1. Create a new class that inherits from `Feed`
2. Define exchange ID, endpoints, and channel mappings
3. Implement `_parse_symbol_data` to handle symbol normalization
4. Create handlers for each supported data type (`_trade`, `_book`, etc.)
5. Implement `message_handler` to route messages to appropriate handlers
6. Implement `subscribe` to handle subscription logic

For authenticated channels, additional methods for authentication are required.

## Summary

Exchange integrations are a core component of Cryptofeed, allowing the library to normalize data from different exchanges into a consistent format. Each exchange implementation handles the unique aspects of that exchange's API while presenting a standard interface to the rest of the system.

By abstracting away exchange-specific details, Cryptofeed provides a unified interface for consuming cryptocurrency market data, making it easier to build applications that work with multiple exchanges.

Sources: [cryptofeed/exchanges/binance.py](cryptofeed/exchanges/binance.py), [cryptofeed/exchanges/bybit.py](cryptofeed/exchanges/bybit.py), [cryptofeed/exchanges/kraken.py](cryptofeed/exchanges/kraken.py), [cryptofeed/exchanges/kucoin.py](cryptofeed/exchanges/kucoin.py), [README.md](README.md)

---

