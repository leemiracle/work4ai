<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 7 Live Trading · fetched 2026-11-19 -->

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/brokers/__init__.py](backtrader/brokers/__init__.py)
- [backtrader/brokers/ibbroker.py](backtrader/brokers/ibbroker.py)
- [backtrader/brokers/oandabroker.py](backtrader/brokers/oandabroker.py)
- [backtrader/brokers/vcbroker.py](backtrader/brokers/vcbroker.py)
- [backtrader/feeds/ibdata.py](backtrader/feeds/ibdata.py)
- [backtrader/feeds/oanda.py](backtrader/feeds/oanda.py)
- [backtrader/feeds/vcdata.py](backtrader/feeds/vcdata.py)
- [backtrader/resamplerfilter.py](backtrader/resamplerfilter.py)
- [backtrader/stores/ibstore.py](backtrader/stores/ibstore.py)
- [backtrader/stores/oandastore.py](backtrader/stores/oandastore.py)
- [backtrader/stores/vcstore.py](backtrader/stores/vcstore.py)
- [samples/ib-cash-bid-ask/ib-cash-bid-ask.py](samples/ib-cash-bid-ask/ib-cash-bid-ask.py)
- [samples/ibtest/ibtest.py](samples/ibtest/ibtest.py)
- [samples/oandatest/oandatest.py](samples/oandatest/oandatest.py)
- [samples/vctest/vctest.py](samples/vctest/vctest.py)

</details>



This page documents the live trading capabilities of backtrader, which enables users to connect to real brokerages and execute trading strategies in real-time. Backtrader supports primarily Interactive Brokers and Oanda as live brokers, with Visual Chart support also available but less commonly used. For historical backtesting, see the core documentation pages.

## Store Pattern and Architecture

Backtrader implements a "store" pattern for live trading which serves as a central connection point between the trading platform and backtrader's components. The store manages the connection to the broker, provides data feeds, and handles order execution.

**Live Trading Architecture**

```mermaid
flowchart TD
    subgraph Backtrader Framework
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        Analyzers["Analyzers"]
        Observers["Observers"]
    end

    subgraph "Store Pattern"
        Store["Store (IBStore/OandaStore)"]
        DataFeed["DataFeed (IBData/OandaData)"]
        Broker["Broker (IBBroker/OandaBroker)"]
    end

    subgraph "External Platform"
        TWS["Trading Platform\n(TWS/Gateway/Oanda API)"]
        Market["Live Market"]
    end
    
    Store <-->|"Connection Management"| TWS
    TWS <-->|"Market Data\nOrder Execution"| Market
    
    Store --> DataFeed
    Store --> Broker
    
    DataFeed --> Cerebro
    Broker --> Cerebro
    
    Cerebro --> Strategy
    Strategy --> Analyzers
    Strategy --> Observers
    
    Strategy -->|"Place Orders"| Broker
    Broker -->|"Order Status\nPosition Updates"| Strategy
    DataFeed -->|"Price Updates"| Strategy
```

Sources: [backtrader/stores/ibstore.py:105-195](backtrader/stores/ibstore.py), [backtrader/stores/oandastore.py:177-201](backtrader/stores/oandastore.py)

**Key Components of Live Trading**

```mermaid
classDiagram
    class Cerebro {
        +run()
        +addstrategy()
        +adddata()
        +setbroker()
    }
    
    class Store {
        +start()
        +stop()
        +getdata()
        +getbroker()
        -connection
    }
    
    class DataFeed {
        +start()
        +stop()
        +islive()
        +haslivedata()
        -queue
    }
    
    class Broker {
        +buy()
        +sell()
        +getposition()
        +getcash()
        +getvalue()
        -order_mapping
    }
    
    class Strategy {
        +next()
        +notify_order()
        +notify_trade()
        +notify_data()
        +notify_store()
    }
    
    Store --> DataFeed : creates
    Store --> Broker : creates
    DataFeed --> Cerebro : provides data
    Broker --> Cerebro : executes orders
    Cerebro --> Strategy : runs
    Strategy --> Broker : places orders
```

Sources: [backtrader/stores/ibstore.py:190-269](backtrader/stores/ibstore.py), [backtrader/feeds/ibdata.py:45-74](backtrader/feeds/ibdata.py), [backtrader/brokers/ibbroker.py:240-254](backtrader/brokers/ibbroker.py)

## Live Trading vs. Backtesting

When running live trading, several key differences exist compared to backtesting:

| Feature | Backtesting | Live Trading |
|---------|-------------|--------------|
| Data Source | Historical data files or APIs | Real-time market data |
| Order Execution | Simulated with broker rules | Real orders sent to broker |
| Timeframe | Can process all data at once (runonce) | Processes one bar at a time as it arrives |
| Strategy Initialization | Complete before processing data | May have partial historical data |
| Error Handling | Minimal, usually data-related | Connection issues, order rejections, etc. |
| Performance | Limited only by computation power | Subject to network latency and API rate limits |

Sources: [backtrader/feeds/ibdata.py:255-258](backtrader/feeds/ibdata.py), [backtrader/feeds/oanda.py:165-168](backtrader/feeds/oanda.py)

## Interactive Brokers Integration

### Setup and Connection

To use Interactive Brokers (IB) with backtrader, you need to have:
- IB TWS (Trader Workstation) or IB Gateway running
- Client ID set up for API connections
- Proper permissions for market data and trading

```mermaid
sequenceDiagram
    participant Strategy
    participant Cerebro
    participant IBStore
    participant IBBroker
    participant IBData
    participant TWS
    
    Strategy->>Cerebro: Create strategy
    Cerebro->>IBStore: Initialize store
    IBStore->>TWS: Connect(host, port, clientId)
    TWS-->>IBStore: Connection status
    
    Cerebro->>IBStore: getdata(dataname)
    IBStore->>IBData: Create data feed
    IBData->>TWS: Request market data
    
    Cerebro->>IBStore: getbroker()
    IBStore->>IBBroker: Create broker
    
    Cerebro->>Strategy: Run strategy
    TWS-->>IBData: Price updates
    IBData-->>Strategy: next() with new data
    
    Strategy->>IBBroker: buy()/sell()
    IBBroker->>TWS: Submit order
    TWS-->>IBBroker: Order status updates
    IBBroker-->>Strategy: notify_order()
```

Sources: [samples/ibtest/ibtest.py:211-233](samples/ibtest/ibtest.py), [backtrader/stores/ibstore.py:300-348](backtrader/stores/ibstore.py)

### Interactive Brokers Configuration

The IBStore class is the central component for IB integration. Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| host | 127.0.0.1 | Hostname where TWS/Gateway is running |
| port | 7496 | Port for connection (7497 for demo) |
| clientId | None (random) | Client ID for TWS connection |
| reconnect | 3 | Number of reconnection attempts |
| timeout | 3.0 | Timeout between reconnection attempts |
| timeoffset | True | Use server time for timestamps |
| notifyall | False | Notify all messages or only errors |

Sources: [backtrader/stores/ibstore.py:176-186](backtrader/stores/ibstore.py)

### IBData Feed

The IBData class handles market data from Interactive Brokers. It supports various contract specifications and data types:

```python
# Create a cerebro instance
cerebro = bt.Cerebro()

# Create an IBStore
store = bt.stores.IBStore(host='127.0.0.1', port=7497)

# Create data feeds
data = store.getdata(dataname='AAPL-STK-SMART-USD', timeframe=bt.TimeFrame.Minutes,
                    compression=1, rtbar=False, historical=False)

# Add the data to cerebro
cerebro.adddata(data)

# Optional: if resampling is needed
cerebro.resampledata(data, timeframe=bt.TimeFrame.Minutes, compression=5)
```

Contract specifications follow formats like:
- Stocks: `TICKER` or `TICKER-STK-EXCHANGE-CURRENCY` (e.g., `AAPL-STK-SMART-USD`)
- Futures: `TICKER-YYYYMM-EXCHANGE-CURRENCY` (e.g., `ES-202103-GLOBEX-USD`)
- Forex: `CUR1.CUR2-CASH-IDEALPRO` (e.g., `EUR.USD-CASH-IDEALPRO`)

Sources: [backtrader/feeds/ibdata.py:47-74](backtrader/feeds/ibdata.py), [samples/ibtest/ibtest.py:273-283](samples/ibtest/ibtest.py)

### IBBroker for Order Management

The IBBroker class handles order creation, submission, and tracking. To use it:

```python
# Get the broker from the store
broker = store.getbroker()
cerebro.setbroker(broker)

# Orders can be placed in the strategy
def next(self):
    if not self.position:  # if no position, buy
        self.buy(size=100, exectype=bt.Order.Market)  # market order
    elif self.position:    # if position exists, sell
        self.sell(size=100, exectype=bt.Order.Limit, price=self.data.close[0]*1.05)  # limit order
```

IBBroker supports all standard backtrader order types:
- Market (`bt.Order.Market`)
- Limit (`bt.Order.Limit`)
- Stop (`bt.Order.Stop`)
- StopLimit (`bt.Order.StopLimit`)
- Close (`bt.Order.Close`)
- StopTrail (`bt.Order.StopTrail`)

Sources: [backtrader/brokers/ibbroker.py:240-304](backtrader/brokers/ibbroker.py), [backtrader/brokers/ibbroker.py:366-391](backtrader/brokers/ibbroker.py)

## Oanda Integration

### Setup and Connection

To use Oanda with backtrader, you need:
- Oanda account (practice or live)
- API token
- Account ID

```mermaid
sequenceDiagram
    participant Strategy
    participant Cerebro
    participant OandaStore
    participant OandaBroker
    participant OandaData
    participant OandaAPI
    
    Strategy->>Cerebro: Create strategy
    Cerebro->>OandaStore: Initialize store
    OandaStore->>OandaAPI: Connect(token, account)
    OandaAPI-->>OandaStore: Account information
    
    Cerebro->>OandaStore: getdata(dataname)
    OandaStore->>OandaData: Create data feed
    OandaData->>OandaAPI: streaming_prices request
    
    Cerebro->>OandaStore: getbroker()
    OandaStore->>OandaBroker: Create broker
    OandaBroker->>OandaAPI: Account positions request
    
    Cerebro->>Strategy: Run strategy
    OandaAPI-->>OandaData: Price updates
    OandaData-->>Strategy: next() with new data
    
    Strategy->>OandaBroker: buy()/sell()
    OandaBroker->>OandaAPI: Create order
    OandaAPI-->>OandaBroker: Order status updates
    OandaBroker-->>Strategy: notify_order()
```

Sources: [backtrader/stores/oandastore.py:177-201](backtrader/stores/oandastore.py), [samples/oandatest/oandatest.py:196-212](samples/oandatest/oandatest.py)

### Oanda Configuration

The OandaStore class manages the connection to Oanda:

| Parameter | Default | Description |
|-----------|---------|-------------|
| token | '' | Oanda API access token |
| account | '' | Oanda account ID |
| practice | False | Use practice environment instead of live |
| account_tmout | 10.0 | Account balance refresh timeout (seconds) |

Sources: [backtrader/stores/oandastore.py:195-200](backtrader/stores/oandastore.py)

### OandaData Feed

OandaData handles market data streaming from Oanda:

```python
# Create a cerebro instance
cerebro = bt.Cerebro()

# Create an OandaStore
store = bt.stores.OandaStore(token='YOUR_API_TOKEN', account='YOUR_ACCOUNT_ID', practice=True)

# Create data feeds (instrument names like "EUR_USD", "SPX500_USD", etc.)
data = store.getdata(dataname='EUR_USD', timeframe=bt.TimeFrame.Minutes,
                   compression=1, bidask=True, useask=False, historical=False)

# Add the data to cerebro
cerebro.adddata(data)
```

OandaData supports these specific timeframes:

| TimeFrame | Compression | Oanda Equivalent |
|-----------|-------------|------------------|
| Seconds | 5, 10, 15, 30 | S5, S10, S15, S30 |
| Minutes | 1, 2, 3, 4, 5, 10, 15, 30 | M1, M2, M3, M4, M5, M10, M15, M30 |
| Minutes | 60, 120, 180, 240, 360, 480 | H1, H2, H3, H4, H6, H8 |
| Days | 1 | D |
| Weeks | 1 | W |
| Months | 1 | M |

Sources: [backtrader/feeds/oanda.py:44-139](backtrader/feeds/oanda.py), [backtrader/stores/oandastore.py:273-295](backtrader/stores/oandastore.py)

### OandaBroker for Order Management

OandaBroker handles order creation and submission to Oanda:

```python
# Get the broker from the store
broker = store.getbroker()
cerebro.setbroker(broker)

# OandaBroker supports bracket orders
def next(self):
    if not self.position:
        price = self.data.close[0]
        # Create a bracket order with stop loss and take profit
        self.buy_bracket(
            size=10,
            exectype=bt.Order.Market,
            price=price,
            stopprice=price - 0.01,
            limitprice=price + 0.01
        )
```

Sources: [backtrader/brokers/oandabroker.py:60-77](backtrader/brokers/oandabroker.py), [samples/oandatest/oandatest.py:149-156](samples/oandatest/oandatest.py)

## Live Data Handling

### Resampling and Replaying

When working with live data, backtrader provides tools to resample or replay data to different timeframes:

```mermaid
flowchart TD
    subgraph "Live Data Processing"
        RT["Real-time Tick/Bar"]
        LB["Live Bar Management"]
        Buffer["Internal Buffer"]
        Resampler["Resampler/Replayer"]
        Strategy["Strategy Processing"]
    
        RT -->|"Raw data"| LB
        LB -->|"Store in buffer"| Buffer
        Buffer -->|"Process according to timeframe"| Resampler
        Resampler -->|"Complete OHLCV bars"| Strategy
    end
```

Sources: [backtrader/resamplerfilter.py:96-183](backtrader/resamplerfilter.py), [backtrader/resamplerfilter.py:435-476](backtrader/resamplerfilter.py)

Key differences in live resampling compared to historical resampling:
- Bars are built incrementally as ticks/data arrive
- Special handling for out-of-sequence data
- Time alignment with market hours
- Need to handle missing data points

Sources: [backtrader/resamplerfilter.py:33-46](backtrader/resamplerfilter.py)

### Time Synchronization

Live trading involves careful time management:

| Issue | Solution in Backtrader |
|-------|------------------------|
| Server/Local time difference | `timeoffset` parameter corrects differences |
| Bar timestamp alignment | `bar2edge` and `rightedge` parameters |
| Late data handling | `takelate` parameter controls acceptance of late data |
| Session end detection | Special handling for market close times |

Sources: [backtrader/stores/ibstore.py:559-571](backtrader/stores/ibstore.py), [backtrader/resamplerfilter.py:440-472](backtrader/resamplerfilter.py)

## Strategy Notifications in Live Trading

Live trading adds additional notification methods to strategies:

```python
class MyStrategy(bt.Strategy):
    def notify_data(self, data, status, *args, **kwargs):
        """Called when data connection status changes"""
        print('Data status:', data._getstatusname(status))
        if status == data.LIVE:
            print('Live trading started')
            
    def notify_store(self, msg, *args, **kwargs):
        """Called for store notifications"""
        print('Store notification:', msg)
        
    def notify_order(self, order):
        """Called on order status changes"""
        if order.status in [order.Completed, order.Cancelled, order.Rejected]:
            print('Order Status:', order.getstatusname())
            
    def notify_trade(self, trade):
        """Called on trade status changes"""
        if trade.isclosed:
            print('Trade closed, PnL:', trade.pnl)
```

Sources: [samples/ibtest/ibtest.py:66-72](samples/ibtest/ibtest.py), [samples/ibtest/ibtest.py:75-77](samples/ibtest/ibtest.py), [samples/oandatest/oandatest.py:65-69](samples/oandatest/oandatest.py)

## Volume Filling and Slippage in Live Trading

In live trading, backtrader's simulated slippage is replaced by real market execution:

### Market Impact Considerations

When transitioning from backtesting to live trading:
- Volume-based order fills don't need simulation, they happen naturally
- Slippage isn't simulated; it's experienced in actual order execution
- Positions are tracked based on actual confirmed fills, not estimates

Sources: [backtrader/brokers/ibbroker.py:257-280](backtrader/brokers/ibbroker.py), [backtrader/brokers/oandabroker.py:258-279](backtrader/brokers/oandabroker.py)

### Real-world Order Types and Executions

Live trading with backtrader supports advanced order specifications:

| Feature | Description |
|---------|-------------|
| Order Types | Market, Limit, Stop, StopLimit, StopTrail, etc. |
| Time in Force | Day, GTC, GTD, IOC |
| OCO Orders | One-Cancels-Other order groups |
| Bracket Orders | Entry + Stop Loss + Take Profit |
| Order Validity | Time-based expiration |

Sources: [backtrader/brokers/ibbroker.py:109-119](backtrader/brokers/ibbroker.py), [samples/ibtest/ibtest.py:143-159](samples/ibtest/ibtest.py)

## Transition from Backtesting to Live Trading

### Best Practices

1. **Historical Warm-up**: Most live data feeds support an initial historical data download:
   ```python
   data = store.getdata(dataname='AAPL', historical=True, fromdate=datetime.datetime.now() - datetime.timedelta(days=5))
   ```

2. **Reconnection Handling**: Set appropriate reconnection parameters
   ```python
   store = bt.stores.IBStore(reconnect=3, timeout=5.0)
   ```

3. **Synchronization**: Use the timeoffset feature to align local and server time
   ```python
   store = bt.stores.IBStore(timeoffset=True, timerefresh=60.0)
   ```

4. **Error Handling**: Implement comprehensive notification handlers

Sources: [backtrader/feeds/ibdata.py:642-646](backtrader/feeds/ibdata.py), [backtrader/feeds/oanda.py:218-236](backtrader/feeds/oanda.py)

## Conclusion

Live trading with backtrader provides a seamless transition from backtesting to real-market execution. The store pattern unifies the interface between different brokers while exposing their specific capabilities. By handling the complex interactions with trading platforms, backtrader lets traders focus on strategy development rather than broker API integration details.

For more specific information about:
- Interactive Brokers integration, see [Interactive Brokers Integration](#7.1)
- Oanda integration, see [Oanda Integration](#7.2)
- Volume filling and slippage, see [Volume Filling and Slippage](#7.3)

---

