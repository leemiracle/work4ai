<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 6 Live Trading · fetched 2026-11-12 -->

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyalgotrade/bitstamp/httpclient.py](pyalgotrade/bitstamp/httpclient.py)
- [pyalgotrade/bitstamp/livebroker.py](pyalgotrade/bitstamp/livebroker.py)
- [pyalgotrade/bitstamp/livefeed.py](pyalgotrade/bitstamp/livefeed.py)
- [pyalgotrade/bitstamp/wsclient.py](pyalgotrade/bitstamp/wsclient.py)
- [pyalgotrade/logger.py](pyalgotrade/logger.py)
- [testcases/bar_test.py](testcases/bar_test.py)
- [testcases/barfeed_test.py](testcases/barfeed_test.py)
- [testcases/bitstamp_test.py](testcases/bitstamp_test.py)
- [testcases/ninjatraderfeed_test.py](testcases/ninjatraderfeed_test.py)
- [testcases/yahoofeed_test.py](testcases/yahoofeed_test.py)

</details>



Live trading is PyAlgoTrade's capability to execute trading strategies in real-time markets with actual order execution. This document covers the architecture, components, and practical aspects of setting up live trading with PyAlgoTrade. For backtesting your strategies before deploying them live, see [Backtesting System](#2).

## Introduction

PyAlgoTrade provides a framework for transitioning from backtesting to live trading with minimal code changes. The live trading system primarily supports cryptocurrency trading through Bitstamp, though the architecture is designed to be extensible.

The library implements an event-driven approach for live trading with the following key components:
- Real-time data feeds that process market data
- Live brokers that execute orders on exchanges
- WebSocket clients for streaming data
- HTTP clients for API interactions

## Live Trading Architecture

```mermaid
graph TD
    subgraph "Live Trading Components"
        A["Strategy"] <-->|"Bars"| B["LiveTradeFeed"]
        A <-->|"Orders"| C["LiveBroker"]
        B -->|"Connects to"| D["WebSocketClient"]
        C -->|"Connects to"| E["HTTPClient"]
        D -->|"Streams"| F["Exchange WebSockets"]
        E -->|"API Calls"| G["Exchange REST API"]
    end
    
    subgraph "Event Flow"
        H["Market Data Events"] --> B
        C --> I["Order Events"]
        I --> A
    end
```

Sources: [pyalgotrade/bitstamp/livefeed.py:97-267](), [pyalgotrade/bitstamp/livebroker.py:96-331](), [pyalgotrade/bitstamp/wsclient.py:96-164]()

## Live Data Feeds

### LiveTradeFeed

PyAlgoTrade's live trading system provides real-time market data through the `LiveTradeFeed` class. This feed connects to exchange WebSocket APIs to receive trade and order book updates.

```mermaid
classDiagram
    class LiveTradeFeed {
        +start()
        +stop()
        +dispatch()
        +getCurrentDateTime()
        +getOrderBookUpdateEvent()
    }
    
    class WebSocketClientThread {
        +start()
        +stop()
        +getQueue()
    }
    
    class WebSocketClient {
        +connect()
        +subscribeChannel()
        +onTrade()
        +onOrderBookUpdate()
    }
    
    LiveTradeFeed --> WebSocketClientThread : creates
    WebSocketClientThread --> WebSocketClient : runs
```

Sources: [pyalgotrade/bitstamp/livefeed.py:97-267](), [pyalgotrade/bitstamp/wsclient.py:96-164](), [pyalgotrade/bitstamp/wsclient.py:167-199]()

Key features of `LiveTradeFeed`:

1. **Real-time trade processing**: Converts exchange trades into bar objects
2. **Order book updates**: Provides bid/ask prices through events
3. **Automatic reconnection**: Maintains WebSocket connections
4. **Event dispatching**: Pushes data to strategy through observer pattern

Example usage:

```python
# Create and start a live feed
feed = LiveTradeFeed()
feed.start()

# Subscribe to order book updates for bid/ask prices
feed.getOrderBookUpdateEvent().subscribe(onOrderBookUpdate)
```

Sources: [testcases/bitstamp_test.py:637-674]()

## Live Brokers

### LiveBroker

The `LiveBroker` class handles order submission, cancellation, and execution tracking in live markets.

```mermaid
classDiagram
    class LiveBroker {
        +submitOrder(order)
        +cancelOrder(order)
        +refreshAccountBalance()
        +getCash()
        +getShares(instrument)
        +createLimitOrder(action, instrument, price, quantity)
    }
    
    class HTTPClient {
        +getAccountBalance()
        +getOpenOrders()
        +buyLimit(price, quantity)
        +sellLimit(price, quantity)
        +cancelOrder(orderId)
        +getUserTransactions()
    }
    
    class TradeMonitor {
        +start()
        +stop()
        +getQueue()
    }
    
    LiveBroker --> HTTPClient : uses
    LiveBroker --> TradeMonitor : monitors trades
```

Sources: [pyalgotrade/bitstamp/livebroker.py:96-331](), [pyalgotrade/bitstamp/livebroker.py:45-94](), [pyalgotrade/bitstamp/httpclient.py:124-237]()

Key features of `LiveBroker`:

1. **Authentication**: Connects to exchange APIs using credentials
2. **Order management**: Submits, tracks, and cancels orders
3. **Position tracking**: Monitors account balances and positions
4. **Transaction monitoring**: Tracks fills through a dedicated monitor thread
5. **Event notifications**: Emits events when orders are filled or cancelled

Example usage:

```python
# Create a live broker with API credentials
broker = LiveBroker(clientId, apiKey, apiSecret)

# Submit a limit order
order = broker.createLimitOrder(Order.Action.BUY, "BTC", 10000, 0.1)
broker.submitOrder(order)
```

Sources: [testcases/bitstamp_test.py:520-635]()

## Paper Trading

For testing strategies with live data but without actual order execution, PyAlgoTrade provides a `PaperTradingBroker` implementation:

```mermaid
flowchart TD
    A["Strategy"] -->|"Same Interface"| B{"Broker Type"}
    B -->|"Testing"| C["PaperTradingBroker"]
    B -->|"Production"| D["LiveBroker"]
    E["LiveTradeFeed"] --> A
    E --> C
    E --> D
```

Sources: [testcases/bitstamp_test.py:270-397]()

Paper trading:
- Uses the same interface as live trading
- Processes real-time market data
- Simulates order execution without actual trades
- Helps validate strategies without financial risk

## Setting Up Live Trading

### Required Components

To set up live trading with PyAlgoTrade, you need to configure:

1. **API credentials**: Client ID, API key, and secret for exchange access
2. **LiveTradeFeed**: For real-time market data
3. **LiveBroker**: For order execution
4. **Strategy**: Your trading logic implementation

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant Feed as LiveTradeFeed
    participant Broker as LiveBroker
    participant Exchange

    User->>Strategy: Create strategy
    User->>Feed: Create LiveTradeFeed
    User->>Broker: Create LiveBroker(clientId, key, secret)
    User->>Strategy: Run
    
    activate Strategy
    Strategy->>Feed: start()
    activate Feed
    Feed->>Exchange: Connect WebSocket
    Exchange-->>Feed: Market data
    
    Strategy->>Broker: start()
    activate Broker
    Broker->>Exchange: Get account info
    Exchange-->>Broker: Balance info
    
    loop Trading Loop
        Feed-->>Strategy: onBars(bars)
        Note over Strategy: Execute strategy logic
        Strategy->>Broker: submitOrder(order)
        Broker->>Exchange: Submit order
        Exchange-->>Broker: Order status
        Broker-->>Strategy: Order event
    end
    
    User->>Strategy: stop()
    Strategy->>Feed: stop()
    Strategy->>Broker: stop()
    deactivate Feed
    deactivate Broker
    deactivate Strategy
```

Sources: [pyalgotrade/bitstamp/livebroker.py:208-250](), [pyalgotrade/bitstamp/livefeed.py:221-256]()

### Example Strategy Setup

```python
# Create and configure the feed
feed = LiveTradeFeed()

# Create and configure the broker with your API credentials
broker = LiveBroker("your_client_id", "your_api_key", "your_api_secret")

# Create your strategy
class MyLiveStrategy(Strategy):
    def __init__(self, feed, broker):
        super(MyLiveStrategy, self).__init__(feed, broker)
        # Subscribe to order book updates to get bid/ask prices
        feed.getOrderBookUpdateEvent().subscribe(self.__onOrderBookUpdate)
        
    def __onOrderBookUpdate(self, orderBookUpdate):
        # Process order book updates (get current bid/ask)
        self.bid = orderBookUpdate.getBidPrices()[0]
        self.ask = orderBookUpdate.getAskPrices()[0]
        
    def onBars(self, bars):
        # Your trading logic here
        if self.shouldBuy():
            self.marketOrder("BTC", 0.01)
        elif self.shouldSell():
            self.marketOrder("BTC", -0.01)

# Create and run the strategy
strategy = MyLiveStrategy(feed, broker)
strategy.run()
```

Sources: [testcases/bitstamp_test.py:201-216]()

## Limitations and Important Notes

### Supported Features

| Feature | Support | Notes |
|---------|---------|-------|
| Exchanges | Bitstamp | Primary exchange supported |
| Instruments | BTC | Bitcoin trading is the main focus |
| Order Types | Limit Orders | Market orders are not supported |
| Data Types | Trades, Order Book | Both available via WebSocket |

### Error Handling

Robust error handling is crucial for live trading. The PyAlgoTrade live trading components include:

1. **Automatic reconnection**: WebSocket clients attempt to reconnect if disconnected
2. **Transaction monitoring**: Separate thread monitors for executed trades
3. **Logging**: Extensive logging through PyAlgoTrade's logger system

Sources: [pyalgotrade/bitstamp/livefeed.py:130-168](), [pyalgotrade/bitstamp/livebroker.py:58-93](), [pyalgotrade/logger.py:17-78]()

## Live Trading vs. Other Modes

```mermaid
flowchart LR
    subgraph "Development Process"
        A["Strategy Development"] --> B["Backtesting"]
        B --> C["Paper Trading"]
        C --> D["Live Trading"]
    end
    
    subgraph "Data Sources"
        E["Historical Data"] --> B
        F["Real-time Data"] --> C
        F --> D
    end
    
    subgraph "Execution"
        G["Simulated"] --> B
        G --> C
        H["Actual Orders"] --> D
    end
```

Sources: [pyalgotrade/bitstamp/broker.py], [pyalgotrade/bitstamp/livebroker.py:96-331]()

## Best Practices

1. **Always test with paper trading first**: Use `PaperTradingBroker` before risking real capital
2. **Implement proper error handling**: Account for network issues and API errors
3. **Monitor positions and orders**: Regularly check that orders are executed as expected
4. **Secure API credentials**: Never commit API keys to source control
5. **Start with small trade sizes**: Test with minimal capital until confident in your system

Sources: [testcases/bitstamp_test.py:270-397]()

## Conclusion

PyAlgoTrade's live trading capabilities allow you to move from backtesting to real-world trading with the same strategy code base. The event-driven architecture provides a consistent interface across backtesting, paper trading, and live trading modes, enabling a smooth development process.

While the current implementation focuses on cryptocurrency trading through Bitstamp, the modular design allows for potential extension to other exchanges and asset classes.

---

