<!-- source: DeepWiki mcp.deepwiki.com · repo ctubio/Krypto-trading-bot · page 6 Core Data Structures · fetched 2026-11-12 -->

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Krypto.ninja-test.h](src/lib/Krypto.ninja-test.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This document describes the foundational data structures used throughout the Krypto-trading-bot system. These structures form the backbone of the trading platform, representing market data, orders, wallets, and communication abstractions. Understanding these core data structures is essential for developers working with the codebase or extending its functionality.

For information about system architecture, see [Architecture](#2). For details about client-server interaction, see [Client-Server Interaction](#2.3).

## Core Data Types

The system defines several fundamental data types that are used throughout the codebase:

```cpp
using Price  = double;
using Amount = double;
using Clock  = long long int;
```

These type aliases provide semantic meaning to otherwise generic numeric types:
- `Price`: Represents cryptocurrency price values (double precision)
- `Amount`: Represents cryptocurrency amounts/quantities (double precision)
- `Clock`: Represents time values in milliseconds since epoch (64-bit integer)

The system also defines several key enumerations:

| Enumeration | Values | Purpose |
|-------------|--------|---------|
| `Connectivity` | `Disconnected`, `Connected` | Represents connection state to exchange |
| `Status` | `Waiting`, `Working`, `Terminated` | Represents order processing status |
| `Side` | `Bid`, `Ask` | Represents trading direction (buy/sell) |
| `TimeInForce` | `GTC`, `IOC`, `FOK` | Represents order time-in-force policies |
| `OrderType` | `Limit`, `Market` | Represents order execution type |

Sources: [src/lib/Krypto.ninja-apis.h:4-9](), [src/lib/Krypto.ninja-lang.h:71-77]()

## Market Data Structures

### Level and Levels

The `Level` and `Levels` structures form the foundation for the orderbook representation.

```mermaid
classDiagram
    class Level {
        +Price price
        +Amount size
    }
    
    class Levels {
        +vector~Level~ bids
        +vector~Level~ asks
        +static Levels reduce(size_t max, Levels levels)
        +static void update(Side side, Price price, Amount size, Levels* levels)
    }

    Levels "1" o-- "many" Level : contains
```

The `Level` structure represents a single price level in the orderbook with:
- `price`: The price point
- `size`: The volume available at this price

The `Levels` structure maintains the complete orderbook with:
- `bids`: Collection of buy orders sorted by price (descending)
- `asks`: Collection of sell orders sorted by price (ascending)
- Static utility methods for reducing levels (limiting depth) and updating levels

Sources: [src/lib/Krypto.ninja-apis.h:11-65]()

### Ticker

The `Ticker` structure provides a snapshot of current market conditions for a trading pair:

```mermaid
classDiagram
    class Ticker {
        +string symbol
        +string base
        +string quote
        +Price price
        +Price bestask
        +Price bestbid
        +Price spread
        +double open
        +Amount volume
    }
```

This structure contains:
- Symbol and currency information (`symbol`, `base`, `quote`)
- Current market prices (`price`, `bestask`, `bestbid`, `spread`)
- Market activity metrics (`open`, `volume`)

Sources: [src/lib/Krypto.ninja-apis.h:67-90]()

## Order and Trading Structures

### Order Structure

The `Order` structure is one of the most critical data structures, representing trading orders with all their attributes and lifecycle state:

```mermaid
classDiagram
    class Order {
        +string symbol
        +Side side
        +Price price
        +Amount quantity
        +Clock time
        +bool isPong
        +string orderId
        +string exchangeId
        +Status status
        +Amount qtyFilled
        +OrderType type
        +TimeInForce timeInForce
        +bool manual
        +Clock latency
        +Price pricePrecision
        +Amount quantityPrecision
        +static Order* update(Order raw, Order* order)
        +static bool replace(Price price, bool isPong, Order* order)
        +static bool cancel(Order* order)
    }
```

Key attributes include:
- Order identification (`orderId`, `exchangeId`, `symbol`)
- Order parameters (`side`, `price`, `quantity`, `type`, `timeInForce`)
- Order state (`status`, `qtyFilled`, `time`, `latency`)
- Precision settings (`pricePrecision`, `quantityPrecision`)
- Metadata flags (`isPong` for ping-pong strategies, `manual` for user-submitted orders)

Static methods provide functionality for order lifecycle management:
- `update()`: Updates an existing order with new information
- `replace()`: Modifies an order's price
- `cancel()`: Marks an order for cancellation

Sources: [src/lib/Krypto.ninja-apis.h:131-207]()

### Trade Structure

The `Trade` structure represents completed trades:

```mermaid
classDiagram
    class Trade {
        +Side side
        +Price price
        +Amount quantity
        +Clock time
    }
```

This simpler structure captures essential trade information:
- `side`: Direction of the trade (buy/sell)
- `price`: Execution price
- `quantity`: Executed amount
- `time`: Timestamp of execution

Sources: [src/lib/Krypto.ninja-apis.h:116-129]()

## Wallet Structure

The `Wallet` structure tracks available and allocated funds:

```mermaid
classDiagram
    class Wallet {
        +Amount amount
        +Amount held
        +string currency
        +Amount total
        +Amount value
        +double profit
        +Wallet& operator=(Wallet raw)
    }
```

Key components:
- `amount`: Available funds (not allocated to orders)
- `held`: Funds allocated to open orders
- `currency`: The currency identifier
- `total`: Sum of available and held funds (`amount + held`)
- `value`: Calculated value in quote currency
- `profit`: Profit/loss tracking

Sources: [src/lib/Krypto.ninja-apis.h:92-114]()

## Gateway Abstraction Hierarchy

The system uses a sophisticated abstraction hierarchy to interact with different cryptocurrency exchanges:

```mermaid
classDiagram
    class GwExchangeData {
        +curl_socket_t loopfd
        +struct decimal
        +bool askForReplace
        +bool askForBalance
        +string (*randId)()
        #struct async
        +virtual void ask_for_data(unsigned int tick)
        +virtual void wait_for_data(Loop* loop)
        +void data(DataEvent ev)
        +void place(Order* order)
        +void replace(Order* order)
        +void cancel(Order* order)
        +void balance()
        #virtual bool async_wallet()
        #virtual vector~Wallet~ sync_wallet()
        #virtual void online(Connectivity connectivity)
    }
    
    class GwExchange {
        +string exchange, apikey, secret, apikeyid
        +string base, quote, symbol
        +string http, ws, unlock
        +Price tickPrice
        +Amount tickSize, minSize, minValue, makeFee, takeFee
        +int maxLevel
        +bool debug
        +Connectivity adminAgreement
        +unordered_map precisions
        +void handshakes(bool nocache)
        +json handshake(bool nocache)
        +void end()
        +void report(Report notes, bool nocache)
        +string latency(function fn)
        +string pairs()
        +virtual string web(string, string) const
        +string web(bool orders) const
        +void disclaimer() const
        +function printer
        +void print(string reason, string highlight) const
        #string webMarket, webOrders
        #virtual void disconnect()
        #virtual bool connected() const
        #virtual json handshakes() const
        #virtual json handshake() const
        #virtual void pairs(string&) const
        #virtual string nonce() const
    }
    
    class Gw {
        +static Gw* new_Gw(string)
    }
    
    class GwApiWs {
        -unsigned int countdown
        -bool subscription
        +void ask_for_data(unsigned int tick)
        +void wait_for_data(Loop* loop)
        #virtual string subscribe()
        #virtual void consume(json)
        #bool connected() const
        #virtual void connect()
        #void emit(string msg)
        #void disconnect()
        #void reconnect(string reason)
        #bool subscribed()
        #bool accept_msg(string msg)
    }

    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwApiWs
```

The gateway classes form the foundation for exchange integration:

1. `GwExchangeData`: Base class that defines data events and core communication methods
   - Handles async events for connectivity, ticker, wallet, levels, orders, and trades
   - Provides interface for placing, replacing, and canceling orders
   - Manages exchange data retrieval

2. `GwExchange`: Extends `GwExchangeData` with exchange-specific information
   - Stores exchange credentials and configuration
   - Manages handshaking with exchanges
   - Provides reporting and monitoring capabilities

3. `Gw`: Factory class for creating specific exchange implementations
   - Provides the `new_Gw` factory method to instantiate appropriate exchange gateway

4. `GwApiWs`: WebSocket-based implementation for exchanges
   - Manages WebSocket connection lifecycle
   - Processes subscription and message handling

Sources: [src/lib/Krypto.ninja-apis.h:209-503]()

### Exchange Connectivity

The system implements several specialized gateway classes to handle different communication protocols:

```mermaid
classDiagram
    GwApiWs <|-- GwApiWsWs
    GwApiWs <|-- GwApiWsFix
    GwApiWs <|-- GwBinance

    class GwApiWsWs {
        #bool connected() const
        #void connect()
        #void disconnect()
        #void emit(string msg)
        #void beam(string msg)
    }
    
    class GwApiWsFix {
        +GwApiWsFix(string t)
        #bool connected() const
        #virtual string logon()
        #void connect()
        #void disconnect()
        #void beam(string msg, string type)
    }
    
    class GwBinance {
        +GwBinance()
        +string web(string base, string quote) const
        #string nonce() const
        #json handshakes() const
        #json handshake() const
    }
```

These specialized classes handle different exchange connectivity requirements:

1. `GwApiWsWs`: For exchanges requiring dual WebSocket connections
2. `GwApiWsFix`: For exchanges using the FIX protocol alongside WebSockets
3. `GwBinance`: Example of a specific exchange implementation

Sources: [src/lib/Krypto.ninja-apis.h:576-673]()

## Communication Protocol Structures

### WebSocket Frame Handling

The `WebSocketFrames` class provides methods for encoding and decoding WebSocket frames:

```mermaid
classDiagram
    class WebSocketFrames {
        #string frame(string data, int opcode, bool mask)
        #string unframe(string& data, string& pong, bool& drop)
    }
```

Key methods:
- `frame()`: Encodes data into a WebSocket frame
- `unframe()`: Decodes incoming WebSocket frames

Sources: [src/lib/Krypto.ninja-data.h:5-66]()

### FIX Protocol Frame Handling

The `FixFrames` class handles Financial Information eXchange (FIX) protocol message encoding and decoding:

```mermaid
classDiagram
    class FixFrames {
        -string target
        -string sender
        +FixFrames(string t, string s)
        #string frame(string data, string type, unsigned long sequence)
        #string unframe(string& data, string& pong, bool& drop)
    }
```

Key methods:
- `frame()`: Creates FIX protocol messages
- `unframe()`: Parses incoming FIX messages

Sources: [src/lib/Krypto.ninja-data.h:68-123]()

## Event Loop and Asynchronous Operations

The system implements a comprehensive event-driven architecture:

```mermaid
classDiagram
    class Loop {
        +class Timer
        +class Async
        +class Poll
        +virtual void timer_ticks_factor(unsigned int) const
        +virtual void timer_1s(TimeEvent)
        +virtual Async* async(function~void()~)
        #virtual curl_socket_t poll()
        #virtual void walk()
        #virtual void end()
    }

    class Timer {
        -unsigned int tick
        -unsigned int ticks
        -vector~TimeEvent~ jobs
        +void ticks_factor(unsigned int factor)
        +void timer_1s()
        +void push_back(TimeEvent data)
    }

    class Async {
        -function~void()~ job
        +Async(function~void()~ data)
        +virtual void wakeup()
        +void ready()
        +void link(function~void()~ data)
    }

    class Poll {
        #curl_socket_t sockfd
        +Poll(curl_socket_t s)
        +virtual void start(curl_socket_t, function~void()~)
        +virtual void stop()
        #virtual void change(int, function~void()~)
    }

    class Events {
        +class Timer
        +class Async
        +class Poll
        -curl_socket_t sockfd
        -Timer timer
        -list~Async~ jobs
        -epoll_event ready[32]
        +Events()
        +void timer_ticks_factor(unsigned int factor) const
        +void timer_1s(TimeEvent data)
        +Loop::Async* async(function~void()~ data)
        #curl_socket_t poll()
        #void walk()
        #void end()
    }

    Loop <|-- Events
    Loop *-- "1" Timer : contains
    Loop *-- "many" Async : contains
    Loop *-- "many" Poll : contains
```

The event loop system provides:

1. `Loop`: Abstract base class defining the event loop interface
   - Manages timers for periodic events
   - Handles asynchronous operations
   - Provides socket polling capabilities

2. `Timer`: Handles periodic events
   - Maintains a collection of callback functions
   - Triggers events on 1-second intervals

3. `Async`: Manages asynchronous operations
   - Provides a mechanism for non-blocking execution
   - Supports callbacks for completion notification

4. `Poll`: Handles socket polling
   - Monitors sockets for I/O readiness
   - Executes callbacks when data is available

5. `Events`: Platform-specific implementation of the event loop
   - Provides concrete implementations for different platforms

Sources: [src/lib/Krypto.ninja-data.h:125-446]()

## Curl HTTP and WebSocket Implementation

The system uses libcurl for HTTP and WebSocket communications:

```mermaid
classDiagram
    class Curl {
        +class WebSocket
        +class WebSocketTwin
        +class FixSocket
        +class Easy
        +class Web
    }

    class Easy {
        #string in
        -string out
        -unique_ptr~CURL~ curl
        #void cleanup()
        #bool connected()
        #CURLcode connect(string url, string header, string res1, string res2)
        #CURLcode send_recv()
        #CURLcode emit(string data)
    }

    class WebSocket {
        +WebSocket()
        +bool connected() const
        +CURLcode connect(string url)
        +void start(curl_socket_t fd, function~void()~ fn)
        +CURLcode send_recv()
        +CURLcode emit(string data, unsigned int opcode)
        +string unframe()
        +void cleanup()
    }

    class WebSocketTwin {
        +WebSocketTwin()
        +bool connected() const
        +CURLcode connect(string url)
        +void start(curl_socket_t fd, function~void()~ fn)
        +CURLcode send_recv()
        +CURLcode emit(string data, unsigned int opcode)
        +string unframe()
        +void cleanup()
    }

    class FixSocket {
        +FixSocket(string target, string sender)
        +bool connected() const
        +CURLcode connect(string url, string logon)
        +void start(curl_socket_t fd, function~void()~ fn)
        +CURLcode send_recv()
        +CURLcode emit(string data, string type)
        +string unframe()
        +void cleanup()
    }

    class Web {
        +static json xfer(string url, string post, Map headers, bool debug)
        +static string document(string path)
        +static string next(string path)
    }

    Curl *-- Easy
    Curl *-- WebSocket
    Curl *-- WebSocketTwin
    Curl *-- FixSocket
    Curl *-- Web
    Easy <|-- WebSocket
    WebSocket <|-- WebSocketTwin
    WebSocket <|-- FixSocket
```

The `Curl` namespace provides several classes for HTTP and WebSocket communications:

1. `Curl::Easy`: Base class for HTTP communication
   - Manages curl handles and connection state
   - Handles data sending and receiving

2. `Curl::WebSocket`: WebSocket client implementation
   - Extends `Easy` with WebSocket protocol handling
   - Manages frame encoding and decoding

3. `Curl::WebSocketTwin`: Dual WebSocket connection manager
   - Used for exchanges requiring multiple WebSocket connections

4. `Curl::FixSocket`: FIX protocol over socket implementation
   - Handles FIX protocol message formatting and parsing

5. `Curl::Web`: Static methods for HTTP operations
   - Provides synchronous HTTP requests
   - Handles document loading

Sources: [src/lib/Krypto.ninja-data.h:458-1035]()

## Bot Framework Components

The framework provides several core components for bot operation:

```mermaid
classDiagram
    class Rollout {
        +Rollout()
        #static string changelog()
        -static void version()
    }

    class Ending {
        +using QuitEvent
        +Ending()
        +void ending(QuitEvent fn)
        -static void meh(int sig)
        -static void halt(int code)
        -static void die(int)
        -static void err(int)
        -static void wtf(int sig)
    }

    class Terminal {
        +struct display
        #bool gobeep
        -Clock warned
        -vector~string~ clogs
        -unsigned int frame
        -vector~string~ spinner
        +void resize() const
        +void repaint(bool spin) const
        +void log(string prefix, string reason, string highlight) const
        +void warn(string prefix, string reason, Clock ratelimit) const
        +void beep() const
        +string spin()
        +string logs(unsigned int rows, string prefix)
        #bool windowed()
        #void with_goodbye()
        -string lines(string reason) const
        -void puke_rainbow(string rain) const
        -string stamp() const
    }

    class Option {
        #using MutableUserArguments
        #struct arguments
        -MutableUserArguments args
        +template<typename T> T arg(string name) const
        #void optional_setup(int argc, char** argv, bool proactive, bool blackhole, bool unmounted)
        -void tidy()
        -void help(vector~Argument~ options, bool proactive, bool unmounted)
    }

    Rollout <|-- Ending
    Terminal <|-- Option
```

These components provide:

1. `Rollout`: Handles version information and changelog
   - Displays version information at startup
   - Retrieves and formats changelog information

2. `Ending`: Manages graceful shutdown and signal handling
   - Registers signal handlers for clean termination
   - Provides error reporting and debugging information

3. `Terminal`: Handles terminal output and formatting
   - Manages screen layout and updates
   - Provides logging and warning functions
   - Handles terminal colors and formatting

4. `Option`: Processes command-line options
   - Parses and validates command-line arguments
   - Provides access to configuration settings

Sources: [src/lib/Krypto.ninja-bots.h:21-530]()

## Data Flow Integration

The following diagram illustrates how the core data structures interact within the system:

```mermaid
flowchart TD
    subgraph "Exchange API"
        ExchangeAPI["Exchange API Endpoints"]
    end

    subgraph "Gateway Layer"
        GwImpl["Exchange Gateway\n(GwBinance, etc.)"]
        WsFrames["WebSocketFrames"]
        FixFrames["FixFrames"]
    end

    subgraph "Core Data Structures"
        MarketData["Market Data\n(Levels, Ticker)"]
        OrderData["Order Management\n(Order, Trade)"]
        AccountData["Account Management\n(Wallet)"]
    end

    subgraph "Event System"
        EventLoop["Event Loop\n(Loop, Events)"]
        AsyncEvents["Async Events\n(Timer, Async, Poll)"]
    end

    subgraph "Trading Bot"
        BotFramework["Bot Framework\n(Terminal, Option)"]
        TradingLogic["Trading Logic"]
    end

    ExchangeAPI <--> |"HTTP/WebSocket/FIX"| GwImpl
    GwImpl --> |"frame/unframe"| WsFrames
    GwImpl --> |"frame/unframe"| FixFrames
    GwImpl --> |"update"| MarketData
    GwImpl --> |"update"| OrderData
    GwImpl --> |"update"| AccountData
    GwImpl <--> |"socket events"| EventLoop
    EventLoop <--> AsyncEvents
    MarketData --> TradingLogic
    OrderData <--> TradingLogic
    AccountData --> TradingLogic
    TradingLogic --> |"place/cancel orders"| GwImpl
    BotFramework --> |"configure"| TradingLogic
    EventLoop --> |"timer events"| TradingLogic
```

This diagram shows:
1. How market data flows from exchange APIs through the gateway layer to the core data structures
2. How the event system orchestrates asynchronous operations
3. How trading logic interacts with market data and order management
4. How the bot framework configures and monitors the trading logic

Sources: [src/lib/Krypto.ninja-apis.h](), [src/lib/Krypto.ninja-data.h](), [src/lib/Krypto.ninja-bots.h]()

## Database Integration

The system uses SQLite for persistent storage of trading data and configuration:

```mermaid
classDiagram
    class Sqlite {
        -sqlite3* db
        -string dbPath
        -bool inmemory
        -unsigned long long dbSize
        +Sqlite(string path, string mode)
        +~Sqlite()
        +void backup()
        +void tables(string q)
        +void backup(string filename)
        +unsigned long long size()
        +vector~string~ select(string q, string column)
        +json select(string q)
        +void insert(string table, json row, bool rm, function fn, string only)
        +void insert(string table, json row, bool rm, function fn)
        +void insert(string table, json row, bool rm)
        +void insert(string table, json row)
        +void insert(string table, json row, bool rm, string only)
        +unsigned int autoincrement(string table)
    }
```

The `Sqlite` class provides:
- Database connection management
- Query execution for select and insert operations
- Database backup and maintenance functions
- JSON integration for data storage and retrieval

Database files are stored at `/var/lib/K/db/K-*.db*` to ensure they survive reinstallations or code updates.

Sources: [src/lib/Krypto.ninja-data.h:1037-1105](), [README.md:233-246]()

## Memory Management and Performance Considerations

The core data structures are designed with performance in mind:

1. **Minimal allocations**: Structures like `Level`, `Trade`, and `Order` use fixed-size memory layouts to minimize heap allocations during high-frequency operations.

2. **Immutable patterns**: Many operations return new copies of data structures rather than modifying them in place to avoid race conditions in multithreaded contexts.

3. **Static utility methods**: Classes like `Levels` and `Order` provide static utility methods to operate on instances, allowing functional-style programming patterns.

4. **Efficient container usage**: The system uses appropriate STL containers based on access patterns - vectors for ordered data (like price levels), unordered_maps for key-lookup data.

5. **Careful string handling**: String operations are minimized in the hot path, with most string formatting deferred to I/O boundaries.

These design choices ensure the system can handle high-frequency trading operations with minimal latency overhead.

Sources: [src/lib/Krypto.ninja-apis.h](), [src/lib/Krypto.ninja-data.h](), [README.md:11]()

---

