<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 7 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/emitter.js](core/emitter.js)
- [core/pluginUtil.js](core/pluginUtil.js)
- [plugins/mongodb/writer.js](plugins/mongodb/writer.js)
- [plugins/postgresql/handle.js](plugins/postgresql/handle.js)
- [plugins/postgresql/reader.js](plugins/postgresql/reader.js)
- [plugins/postgresql/scanner.js](plugins/postgresql/scanner.js)
- [plugins/postgresql/util.js](plugins/postgresql/util.js)
- [plugins/postgresql/writer.js](plugins/postgresql/writer.js)
- [plugins/sqlite/handle.js](plugins/sqlite/handle.js)
- [plugins/sqlite/reader.js](plugins/sqlite/reader.js)
- [plugins/sqlite/util.js](plugins/sqlite/util.js)
- [plugins/sqlite/writer.js](plugins/sqlite/writer.js)

</details>



This page documents how Gekko stores, retrieves, and manages market data through its database adapters. It covers the architecture of Gekko's data storage system, supported database options, and internal data flow mechanisms. For information about importing market data from exchanges, see [Import System](#7.3).

## Database Architecture

Gekko uses a plugin-based database architecture to store market data, primarily candle (OHLCV) information. The system is designed to support multiple database backends through database adapters, each implemented as a plugin.

### Supported Databases

Gekko currently supports the following databases:

| Database    | Plugin Location        | Description                                              |
|-------------|------------------------|----------------------------------------------------------|
| SQLite      | `/plugins/sqlite/`     | File-based database, good for local single-user setups   |
| PostgreSQL  | `/plugins/postgresql/` | Client-server database, suitable for production use      |
| MongoDB     | `/plugins/mongodb/`    | Document-oriented database, alternative storage option   |

### Architectural Overview

```mermaid
graph TD
    subgraph "Gekko Core"
        GekkoStream["GekkoStream"]
        CandleWriter["Candle Writer Plugin"]
    end

    subgraph "Database Abstraction"
        DBAdapter["Database Adapters"]
        Reader["Reader Interface"]
        Writer["Writer Interface"]
    end

    subgraph "Database Implementations"
        SQLite["SQLite"]
        PostgreSQL["PostgreSQL"]
        MongoDB["MongoDB"]
    end

    GekkoStream --> CandleWriter
    CandleWriter --> DBAdapter
    DBAdapter --> Reader
    DBAdapter --> Writer
    
    Reader --> SQLite
    Reader --> PostgreSQL
    Reader --> MongoDB
    
    Writer --> SQLite
    Writer --> PostgreSQL
    Writer --> MongoDB
```

Sources: [plugins/sqlite/handle.js](), [plugins/postgresql/handle.js](), [plugins/mongodb/writer.js](), [core/pluginUtil.js]()

## Database Adapter Components

Each database adapter in Gekko consists of several key components:

```mermaid
classDiagram
    class "Handle" {
        +initDB()
        -connectionSetup
    }
    
    class "Writer" {
        +processCandle(candle)
        +writeCandles()
        +finalize()
        -cache
    }
    
    class "Reader" {
        +mostRecentWindow(from, to)
        +get(from, to, what)
        +count(from, to)
        +countTotal()
        +getBoundry()
        +tableExists(name)
        +close()
    }
    
    class "Util" {
        +table(name)
        +settings
    }
    
    Handle <-- Writer: uses
    Handle <-- Reader: uses
    Writer --> Util: uses for table names
    Reader --> Util: uses for table names
```

Sources: [plugins/sqlite/handle.js](), [plugins/sqlite/writer.js](), [plugins/sqlite/reader.js](), [plugins/sqlite/util.js](), [plugins/postgresql/handle.js](), [plugins/postgresql/writer.js](), [plugins/postgresql/reader.js](), [plugins/postgresql/util.js]()

## Data Models

Gekko primarily stores candlestick data in its databases. The candle schema is consistent across all database adapters.

### Candle Schema

| Field       | Type    | Description                                     |
|-------------|---------|-------------------------------------------------|
| id/start    | Integer | Unix timestamp marking the start of the candle  |
| open        | Float   | Opening price of the period                     |
| high        | Float   | Highest price during the period                 |
| low         | Float   | Lowest price during the period                  |
| close       | Float   | Closing price of the period                     |
| vwp         | Float   | Volume-weighted price                           |
| volume      | Float   | Total volume during the period                  |
| trades      | Integer | Number of trades during the period              |

Sources: [plugins/sqlite/writer.js:21-35](), [plugins/postgresql/handle.js:92-104](), [plugins/mongodb/writer.js:34-47]()

## Data Flow

Gekko processes market data through several stages, from acquisition to storage:

```mermaid
sequenceDiagram
    participant Exchange
    participant Market as "Market Fetcher"
    participant Stream as "Gekko Stream"
    participant Writer as "Candle Writer"
    participant DB as "Database"
    
    Exchange->>Market: Raw Market Data
    Market->>Stream: Processed Candles
    Stream->>Writer: processCandle(candle)
    
    Note over Writer: Add to cache
    
    alt Cache threshold reached
        Writer->>Writer: writeCandles()
        Writer->>DB: Batch Insert
    end
    
    Note over Writer,DB: On finalize()
    Writer->>Writer: writeCandles()
    Writer->>DB: Final Batch Insert
```

Sources: [plugins/sqlite/writer.js:51-91](), [plugins/postgresql/writer.js:17-52](), [plugins/mongodb/writer.js:28-62]()

## Reader/Writer Pattern

Gekko uses a Reader/Writer pattern to separate data reading and writing operations.

### Writer

The Writer handles storing candle data in the database:

1. **Buffering**: Candles are buffered in memory to reduce database writes
2. **Batch Writing**: Candles are written in batches for better performance
3. **Transaction Support**: Some adapters (SQLite, PostgreSQL) use transactions for data integrity

```mermaid
flowchart TD
    subgraph "Writer Process"
        ProcessCandle["processCandle(candle)"]
        Cache["Cache"]
        WriteCandles["writeCandles()"]
        Transaction["Transaction Handling"]
        DBInsert["Database Insert"]
    end
    
    ProcessCandle --> Cache
    Cache --> |"Threshold reached"| WriteCandles
    WriteCandles --> Transaction
    Transaction --> DBInsert
```

Sources: [plugins/sqlite/writer.js:51-91](), [plugins/postgresql/writer.js:17-52](), [plugins/mongodb/writer.js:28-62]()

### Reader

The Reader handles retrieving candle data from the database:

1. **Time Window Queries**: Data is retrieved based on time windows
2. **Gap Detection**: The reader can detect gaps in candle data
3. **Range Queries**: Support for counting and retrieving ranges of candles

```mermaid
flowchart TD
    subgraph "Reader Functions"
        MostRecent["mostRecentWindow(from, to)"]
        Get["get(from, to, what)"]
        Count["count(from, to)"]
        Boundry["getBoundry()"]
    end
    
    MostRecent --> |"Returns complete window"| Result1["Time Window"]
    Get --> |"Returns candles"| Result2["Candle Array"]
    Count --> |"Returns count"| Result3["Count"]
    Boundry --> |"Returns range"| Result4["Min/Max Time"]
```

Sources: [plugins/sqlite/reader.js:15-76](), [plugins/postgresql/reader.js:17-92]()

## Database Adapter Implementation Details

### SQLite Adapter

The SQLite adapter creates a file-based database with the naming pattern: `[exchange]_[version].db`

#### Key Components:
- **Handle**: Initializes the database connection with appropriate journal mode
- **Writer**: Buffers and writes candles in batches using transactions
- **Reader**: Provides methods to query candles within time windows
- **Util**: Manages table names following the pattern `[type]_[currency]_[asset]`

#### Database Setup:
```javascript
// Database initialization from SQLite handle.js
var db = new sqlite3.Database(fullPath);
db.run('PRAGMA synchronous = ' + syncMode);
db.run('PRAGMA journal_mode = ' + journalMode);
db.configure('busyTimeout', 10000);
```

Sources: [plugins/sqlite/handle.js:47-57](), [plugins/sqlite/writer.js:9-15](), [plugins/sqlite/reader.js:9-12]()

### PostgreSQL Adapter

The PostgreSQL adapter connects to a PostgreSQL server using either a single-database or multi-database approach.

#### Key Components:
- **Handle**: Manages database connections and table creation
- **Writer**: Writes candles using SQL transactions with conflict handling
- **Reader**: Provides query methods using connection pooling
- **Util**: Manages schema and table naming with support for different configurations
- **Scanner**: Scans PostgreSQL databases to find available market data

#### Single vs. Multi-Database:
The PostgreSQL adapter can operate in two modes:
1. **Single-Database**: All exchange data stored in one database (configured via `postgresql.database`)
2. **Multi-Database**: Each exchange gets its own database (default)

Sources: [plugins/postgresql/handle.js:25-88](), [plugins/postgresql/util.js:11-20](), [plugins/postgresql/scanner.js:26-28]()

### MongoDB Adapter

The MongoDB adapter stores candles as documents in collections.

#### Key Components:
- **Writer**: Stores candles in the history collection and advice in the advice collection
- **Collections**: `history` for candles and `advice` for trading advice

Sources: [plugins/mongodb/writer.js:11-26]()

## Configuration

### SQLite Configuration

```javascript
config.sqlite = {
  path: 'plugins/sqlite/sqlite.js',
  version: 0.1,
  dataDirectory: 'history',
  dependencies: [{
    module: 'sqlite3',
    version: '3.1.4'
  }],
  journalMode: 'PERSIST' // PERSIST, WAL
};
```

### PostgreSQL Configuration

```javascript
config.postgresql = {
  path: 'plugins/postgresql/postgresql.js',
  version: 0.1,
  connectionString: 'postgres://user:pass@localhost',
  database: null, // if set, uses one database for all exchanges
  schema: 'public',
  dependencies: [{
    module: 'pg',
    version: '7.4.3'
  }]
};
```

Sources: [plugins/sqlite/handle.js:8-22](), [plugins/postgresql/handle.js:11-26](), [plugins/postgresql/util.js:16-28]()

## Data Management in Different Modes

Gekko operates in different modes, each with specific requirements for data management:

| Mode       | Description                       | Data Management Behavior                       |
|------------|-----------------------------------|------------------------------------------------|
| Realtime   | Live market monitoring            | Creates database if needed, appends new data   |
| Importer   | Import historical data            | Creates database if needed, bulk imports data  |
| Backtest   | Test strategies on historical data| Requires existing database, read-only access   |

Sources: [plugins/sqlite/handle.js:33-45](), [plugins/postgresql/handle.js:31-74]()

## Reader Functions

The database reader is responsible for retrieving market data for backtesting and analysis. Key functions include:

### mostRecentWindow

Finds the most recent complete data window between two timestamps:

```javascript
reader.mostRecentWindow(from, to, function(window) {
  // window contains { from: timestamp, to: timestamp }
});
```

This function is crucial for backtesting as it:
1. Checks if data exists for the entire requested period
2. Detects gaps in the data
3. Returns the largest continuous data window available

### getBoundry

Retrieves the oldest and newest candle timestamps in the database:

```javascript
reader.getBoundry(function(err, boundry) {
  // boundry contains { first: timestamp, last: timestamp }
});
```

Sources: [plugins/sqlite/reader.js:15-77](), [plugins/sqlite/reader.js:139-162](), [plugins/postgresql/reader.js:17-93](), [plugins/postgresql/reader.js:177-202]()

## Writer Functions

The database writer is responsible for storing market data. Key functions include:

### processCandle

Adds a candle to the write cache:

```javascript
writer.processCandle(candle, function() {
  // Called when candle is processed
});
```

### writeCandles

Writes cached candles to the database:

```javascript
writer.writeCandles(); // Batches candles in a transaction
```

### finalize

Ensures all cached candles are written before shutting down:

```javascript
writer.finalize(function() {
  // Called when all data is written
});
```

Sources: [plugins/sqlite/writer.js:93-105](), [plugins/postgresql/writer.js:54-66](), [plugins/mongodb/writer.js:64-84]()

## Data Scanning

Gekko can scan the database to discover available markets and timeframes. This is particularly useful for the UI to show which markets have data available for backtesting.

The PostgreSQL adapter includes a scanner that:
1. Discovers all databases (if in multi-database mode)
2. Identifies tables with candle data
3. Extracts exchange, currency, and asset information from table names

Sources: [plugins/postgresql/scanner.js:13-93]()

---

