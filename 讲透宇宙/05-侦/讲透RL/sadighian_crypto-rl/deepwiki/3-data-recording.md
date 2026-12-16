<!-- source: DeepWiki mcp.deepwiki.com · repo sadighian/crypto-rl · page 3 Data Recording · fetched 2026-12-07 -->

# Data Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_recorder/bitfinex_connector/bitfinex_orderbook.py](data_recorder/bitfinex_connector/bitfinex_orderbook.py)
- [data_recorder/coinbase_connector/coinbase_orderbook.py](data_recorder/coinbase_connector/coinbase_orderbook.py)
- [data_recorder/connector_components/orderbook.py](data_recorder/connector_components/orderbook.py)
- [data_recorder/connector_components/price_level.py](data_recorder/connector_components/price_level.py)
- [data_recorder/database/database.py](data_recorder/database/database.py)
- [data_recorder/database/viz.py](data_recorder/database/viz.py)
- [data_recorder/tests/test_simulator.py](data_recorder/tests/test_simulator.py)
- [gym_trading/utils/position.py](gym_trading/utils/position.py)
- [recorder.py](recorder.py)

</details>



## Purpose and Scope

The Data Recording system in the crypto-rl repository is responsible for capturing, processing, and storing cryptocurrency market data. It connects to cryptocurrency exchanges (Coinbase Pro and Bitfinex), subscribes to their data feeds, records full limit order book (LOB) and trade tick data, and stores this information in an Arctic Tickstore database (MongoDB) for later use in training reinforcement learning agents.

This page focuses specifically on the data collection and storage aspects of the system. For information about replaying historical data and feature extraction, see [Simulator](#3.3).

Sources: [README.md:16-22]()

## System Architecture

The Data Recording system consists of several interconnected components that work together to collect and store market data from cryptocurrency exchanges.

### Component Overview

```mermaid
graph TD
    subgraph "Data Recording System"
        Recorder["Recorder Class"]
        CB["CoinbaseClient"]
        BF["BitfinexClient"]
        CBLOB["CoinbaseOrderBook"]
        BFLOB["BitfinexOrderBook"]
        DB["Database / Arctic"]
        Timer["Timer Worker"]
    end
    
    Recorder --> CB
    Recorder --> BF
    CB --> CBLOB
    BF --> BFLOB
    CBLOB --> DB
    BFLOB --> DB
    Recorder --> Timer
    Timer --> CBLOB
    Timer --> BFLOB
    
    subgraph "External Systems"
        CoinbasePro["Coinbase Pro API"]
        Bitfinex["Bitfinex API"]
    end
    
    CoinbasePro --> CB
    Bitfinex --> BF
```

The core components are:

1. **Recorder**: The main class responsible for initiating connections to exchanges and managing the overall recording process
2. **Exchange Clients**: CoinbaseClient and BitfinexClient that establish WebSocket connections to their respective exchanges
3. **Order Books**: CoinbaseOrderBook and BitfinexOrderBook that process incoming market data and maintain the state of the limit order book
4. **Database**: Handles connection to Arctic Tickstore and stores the market data
5. **Timer Worker**: A recurring timer that triggers snapshots of the order book at regular intervals

Sources: [recorder.py:12-47](), [data_recorder/connector_components/orderbook.py:14-39]()

## Data Recording Process

The data recording process follows a specific flow from connection establishment to data storage:

```mermaid
sequenceDiagram
    participant Recorder
    participant ExchangeClient
    participant OrderBook
    participant Database
    participant Exchange
    
    Recorder->>ExchangeClient: Initialize connection
    ExchangeClient->>OrderBook: Create order book
    OrderBook->>Database: Initialize database connection
    ExchangeClient->>Exchange: Subscribe to market data
    Exchange-->>ExchangeClient: Initial book snapshot
    ExchangeClient-->>OrderBook: Load book snapshot
    
    loop For each market data message
        Exchange-->>ExchangeClient: WebSocket message
        ExchangeClient-->>OrderBook: new_tick(msg)
        OrderBook->>OrderBook: Process and update book
        OrderBook->>Database: Store tick data
    end
    
    loop Every N seconds (SNAPSHOT_RATE)
        Recorder->>OrderBook: Timer worker trigger
        OrderBook->>OrderBook: render_book()
        Note over OrderBook: Snapshot of current LOB state
    end
```

### Initialization

1. The main entry point [recorder.py]() creates one `Recorder` instance for each currency pair defined in the `BASKET` configuration
2. Each `Recorder` initializes clients for Coinbase and Bitfinex
3. A timer is started that triggers at regular intervals (defined by `SNAPSHOT_RATE`)
4. Exchange clients establish WebSocket connections and subscribe to market data feeds

Sources: [recorder.py:12-47](), [recorder.py:116-121]()

### Market Data Processing

1. Incoming WebSocket messages from exchanges are processed by the respective exchange client
2. Messages are parsed and passed to the order book through the `new_tick()` method
3. The order book updates its internal state based on the message type:
   - For order additions, modifications, or cancellations, the order book is updated accordingly
   - For trades, the trade trackers record the notional value of the trade
4. Each message is also stored in the database

Sources: [data_recorder/coinbase_connector/coinbase_orderbook.py:98-209](), [data_recorder/bitfinex_connector/bitfinex_orderbook.py:15-138]()

### Regular Snapshots

The Timer Worker runs every N seconds (defined by `SNAPSHOT_RATE` in configurations.py) and performs the following tasks:

1. Checks if both order books (Coinbase and Bitfinex) have finished warming up
2. If both are ready, calls the `render_book()` method on each order book
3. `render_book()` captures the current state of the limit order book and produces a feature set that includes:
   - Midpoint price
   - Spread
   - Buy and sell trade notional values
   - Bid and ask price levels and volumes

This snapshot process allows for capturing the state of the order book at regular intervals, which can later be used for feature extraction and agent training.

Sources: [recorder.py:69-113](), [data_recorder/connector_components/orderbook.py:69-95]()

## Limit Order Book Structure

The Limit Order Book is a key data structure that tracks all open orders in the market. The system maintains separate order books for each exchange and currency pair.

```mermaid
graph TD
    subgraph "OrderBook Structure"
        MainBook["OrderBook Class"]
        Bids["Bids"]
        Asks["Asks"]
        BuyTracker["Buy Tracker"]
        SellTracker["Sell Tracker"]
    end
    
    MainBook --> Bids
    MainBook --> Asks
    MainBook --> BuyTracker
    MainBook --> SellTracker
    
    subgraph "Price Levels"
        PL1["PriceLevel 1"]
        PL2["PriceLevel 2"]
        PL3["PriceLevel n"]
    end
    
    Bids --> PL1
    Bids --> PL2
    Bids --> PL3
    
    subgraph "Price Level Attributes"
        Price["Price"]
        Quantity["Quantity"]
        Notional["Notional Value"]
        OrderFlow["Order Flow Metrics"]
    end
    
    PL1 --> Price
    PL1 --> Quantity
    PL1 --> Notional
    PL1 --> OrderFlow
```

### Order Book Components

1. **Bids and Asks**: Two separate collections of price levels for buy and sell orders
2. **Trade Trackers**: Track the total notional value of buy and sell trades
3. **Price Levels**: Each price level represents a price point in the order book and contains:
   - Price: The price of the level
   - Quantity: Total volume available at this price
   - Notional Value: Total value (price × quantity)
   - Order Flow Metrics: Counters for limit orders, market orders, and cancellations

Sources: [data_recorder/connector_components/orderbook.py:14-151](), [data_recorder/connector_components/price_level.py:1-204]()

## Database Storage

The system uses Arctic, a high-performance time series database built on MongoDB, to store the recorded market data.

```mermaid
graph TD
    subgraph "Database System"
        DB["Database Class"]
        Arctic["Arctic Tickstore"]
        BatchBuffer["Batch Buffer"]
    end
    
    DB --> Arctic
    DB --> BatchBuffer
    BatchBuffer --> Arctic
    
    subgraph "Data Records"
        Orders["Order Messages"]
        Trades["Trade Messages"]
        BookUpdates["Book Updates"]
        Snapshots["Book Snapshots"]
    end
    
    Orders --> BatchBuffer
    Trades --> BatchBuffer
    BookUpdates --> BatchBuffer
    Snapshots --> BatchBuffer
```

### Data Storage Process

1. The `Database` class initializes a connection to Arctic upon instantiation
2. Each incoming tick is passed to the `new_tick()` method
3. Ticks are accumulated in a list until `BATCH_SIZE` ticks are collected
4. The batch is then written to the Arctic Tickstore
5. The storage is organized by currency symbol

The stored data includes various types of messages:
- Order additions, modifications, and cancellations
- Trade executions
- Book snapshots and updates

Sources: [data_recorder/database/database.py:15-67]()

### Data Retrieval

The database also provides methods for retrieving historical data for replay or analysis:

1. `get_tick_history()`: Retrieves ticks for a specified currency and date range
2. `_query_arctic()`: Internal method that performs the actual query to Arctic

These methods are used by the [Simulator](#3.3) to replay historical data for feature extraction and agent training.

Sources: [data_recorder/database/database.py:68-135]()

## Configuration and Usage

### Configuration Options

The data recording system can be configured through the `configurations.py` file, which includes:

- `BASKET`: List of cryptocurrency pairs to record, with format `[(Coinbase_Instrument_Name, Bitfinex_Instrument_Name), ...]`
- `SNAPSHOT_RATE`: How often to take snapshots of the order book (in seconds)
- `RECORD_DATA`: Boolean flag to enable/disable data recording
- `BATCH_SIZE`: Number of ticks to accumulate before writing to the database

Example configuration:
```python
SNAPSHOT_RATE = 5  # Every 5 seconds
BASKET = [('BTC-USD', 'tBTCUSD'),
         ('ETH-USD', 'tETHUSD'),
         ('LTC-USD', 'tLTCUSD')]
RECORD_DATA = True
BATCH_SIZE = 1000
```

Sources: [README.md:124-136]()

### Starting the Recorder

To start recording data:

1. Ensure MongoDB and Arctic are installed and running
2. Configure the currency pairs in `configurations.py`
3. Run the recorder script:
   ```
   python recorder.py
   ```

The system will establish connections to the exchanges, begin recording market data, and store it in the Arctic Tickstore. It will continue running until manually stopped.

Sources: [README.md:142-144](), [recorder.py:116-128]()

## Extracting Features from Recorded Data

After data has been recorded, it can be processed to extract features for training reinforcement learning agents. This is done using the [Simulator](#3.3), which:

1. Queries the Arctic database for historical data
2. Replays the data to reconstruct the limit order book at each point in time
3. Extracts stationary features from the order book
4. Exports these features to compressed CSV files

Example of how to extract features from recorded data:
```python
from data_recorder.database.simulator import Simulator

sim = Simulator()
query = {
    'ccy': ['BTC-USD'],  # Parameter must be a list
    'start_date': 20190101,  # Parameter format for dates (YYYYMMDD)
    'end_date': 20190102,
}
sim.extract_features(query)
```

Sources: [data_recorder/tests/test_simulator.py:53-71]()

---

