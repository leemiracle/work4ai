<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 7 Data Persistence · fetched 2026-11-12 -->

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/persister.ts](src/service/persister.ts)
- [src/service/web.ts](src/service/web.ts)

</details>



This document describes the data persistence mechanisms used in Tribeca to store and retrieve market data, orders, trades, positions, and other trading-related information. The persistence layer provides reliable storage for historical data and enables the system to recover its state after restarts.

## Overview

Tribeca uses MongoDB as its primary storage system for persisting application data. The persistence implementation provides both immediate and batch-based persistence strategies, along with methods for retrieving the latest data entry or querying historical data with various filters.

```mermaid
graph TD
    subgraph "Components"
        TS["Trading Service"]
        MS["Messaging System"]
        EB["Exchange Brokers"]
    end
    
    subgraph "Persistence Layer"
        PI["Persistence Interfaces"]
        RP["RepositoryPersister"]
        P["Persister"]
        WP["StandaloneHttpPublisher"]
    end
    
    subgraph "Storage"
        DB[(MongoDB)]
    end
    
    subgraph "External Access"
        API["HTTP API /data/..."]
        UI["Web UI"]
    end
    
    TS --> PI
    MS --> PI
    EB --> PI
    
    PI --> RP
    PI --> P
    
    RP --> DB
    P --> DB
    
    WP --> P
    API --> WP
    UI --> API
```

Sources: [src/service/persister.ts](), [src/service/web.ts]()

## Persistence Architecture

The persistence architecture is built around a set of interfaces and implementations that provide flexible storage and retrieval capabilities. Data objects that need to be persisted typically implement the `Persistable` interface, which includes common properties like timestamp, currency pair, and exchange.

```mermaid
classDiagram
    class Persistable {
        <<interface>>
        time?: Date
        pair?: CurrencyPair
        exchange?: Exchange
    }
    
    class IPersist~T~ {
        <<interface>>
        persist(data: T): void
    }
    
    class ILoadLatest~T~ {
        <<interface>>
        loadLatest(): Promise~T~
    }
    
    class ILoadAll~T~ {
        <<interface>>
        loadAll(limit?: number, query?: Object): Promise~T[]~
    }
    
    class RepositoryPersister~T~ {
        -collection: mongodb.Collection
        -_defaultParameter: T
        -_dbName: string
        -_exchange: Exchange
        -_pair: CurrencyPair
        +loadLatest(): Promise~T~
        +persist(report: T): void
    }
    
    class Persister~T~ {
        -collection: mongodb.Collection
        -_persistQueue: T[]
        -_dbName: string
        -_exchange: Exchange
        -_pair: CurrencyPair
        +loadAll(limit?: number, query?: Object): Promise~T[]~
        +persist(report: T): void
    }
    
    class StandaloneHttpPublisher~T~ {
        -_wrapped: IPublish~T~
        -route: string
        -_httpApp: express.Application
        -_persister: ILoadAll~T~
        +publish(): void
        +registerSnapshot(generator: () => T[]): void
    }
    
    IPersist <|-- ILoadLatest
    IPersist <|-- ILoadAll
    ILoadLatest <|.. RepositoryPersister
    ILoadAll <|.. Persister
    Persistable <-- Persister
    ILoadAll <-- StandaloneHttpPublisher
```

Sources: [src/service/persister.ts:21-37](), [src/service/persister.ts:39-156](), [src/service/web.ts:16-51]()

## Core Persistence Components

### Persistence Interfaces

The persistence system is built on several key interfaces:

1. **Persistable** - Base interface for objects that can be persisted
   ```typescript
   export interface Persistable {
       time?: Date;
       pair?: Models.CurrencyPair;
       exchange?: Models.Exchange;
   }
   ```

2. **IPersist\<T\>** - Basic interface for persisting data
   ```typescript
   export interface IPersist<T> {
       persist(data: T): void;
   }
   ```

3. **ILoadLatest\<T\>** - Interface for loading the most recent record
   ```typescript
   export interface ILoadLatest<T> extends IPersist<T> {
       loadLatest(): Promise<T>;
   }
   ```

4. **ILoadAll\<T\>** - Interface for loading multiple records
   ```typescript
   export interface ILoadAll<T> extends IPersist<T> {
       loadAll(limit?: number, query?: Object): Promise<T[]>;
   }
   ```

These interfaces provide a standardized way to persist and retrieve data across the application.

Sources: [src/service/persister.ts:21-37]()

### Repository Persister

The `RepositoryPersister` class implements the `ILoadLatest<T>` interface and is designed for persisting configuration or repository data where only the latest record is relevant.

Key features:
- Persists data immediately to MongoDB upon calling `persist()`
- Provides `loadLatest()` to retrieve the most recent record for a specific exchange and currency pair
- Sets default exchange and pair for records if not specified

Sources: [src/service/persister.ts:39-81]()

### Batch Persister

The `Persister` class implements the `ILoadAll<T>` interface and is designed for time-series data where historical records are important (trades, orders, market data, etc.).

Key features:
- Uses a batch persistence approach with a queue
- Flushes the queue to MongoDB every 10 seconds
- Provides `loadAll()` method with support for limit and query parameters
- Automatically adds timestamps and exchange/pair information if not present

The batch approach reduces database load for high-frequency data.

Sources: [src/service/persister.ts:83-156]()

## Persistence Workflow

The following sequence diagram illustrates how data moves through the persistence system:

```mermaid
sequenceDiagram
    participant TC as "Trading Component"
    participant P as "Persister<T>"
    participant DB as "MongoDB"
    
    TC->>P: persist(data)
    Note over P: Add to _persistQueue
    
    loop Every 10 seconds
        P->>P: Process _persistQueue
        opt Queue not empty
            P->>P: Convert data (add time/exchange/pair if needed)
            P->>DB: collection.insertMany(docs)
            alt Successful insertion
                Note over P: Empty _persistQueue
            else Error
                Note over P: Keep data in queue for retry
            end
        end
    end
    
    Note over TC,DB: Data Retrieval Flow
    
    TC->>P: loadAll(limit, query)
    P->>DB: find(selector)
    opt Apply limit
        P->>DB: count(selector)
        P->>DB: limit(n).skip(count-limit)
    end
    DB->>P: Return documents
    P->>P: Convert documents
    P->>TC: Return converted data
```

Sources: [src/service/persister.ts:86-112](), [src/service/persister.ts:114-154]()

## Database Connection

The system connects to MongoDB using the connection URL specified in the application configuration:

```typescript
export function loadDb(config: Config.IConfigProvider) {
    return mongodb.MongoClient.connect(config.GetString("MongoDbUrl"));
}
```

This connection is established during the application startup and is used throughout the system for data persistence.

Sources: [src/service/persister.ts:17-19]()

## HTTP API for Persisted Data

The `StandaloneHttpPublisher` class extends the persistence system by providing HTTP endpoints to access persisted data. It wraps a regular publisher and a persister implementation to enable data access through REST API endpoints.

Key features:
- Creates HTTP endpoints under the `/data/` path for each registered route
- Supports query parameters:
  - `max`: Maximum number of records to return
  - `start_time`: Filter records starting from a specific time
- Integrates with the messaging system's publish/subscribe mechanism

Example URL: `/data/trades?max=100&start_time=2023-01-01T00:00:00Z`

Sources: [src/service/web.ts:16-51]()

## Data Access Patterns

```mermaid
flowchart TD
    subgraph "Access Patterns"
        direction LR
        LP["Load Latest"] --> RP["RepositoryPersister.loadLatest()"]
        HP["Historical Data"] --> BP["Persister.loadAll()"]
        WA["Web Access"] --> SHP["StandaloneHttpPublisher"]
    end
    
    subgraph "Query Parameters"
        direction LR
        L["limit: number"] --> BP
        Q["query: Object"] --> BP
        MAX["max: number"] --> SHP
        ST["start_time: Date"] --> SHP
    end
    
    subgraph "DB Operations"
        RP --> F1["find().limit(1).sort({$natural: -1})"]
        BP --> F2["find(selector).limit(n).skip(m)"]
        SHP --> BP
    end
```

Sources: [src/service/persister.ts:42-55](), [src/service/persister.ts:86-112](), [src/service/web.ts:23-42]()

## Persistence Properties

The system automatically adds the following properties to persisted data if they're not already present:

| Property | Description | Added By |
|----------|-------------|----------|
| `time` | Timestamp when the data was created | Persister |
| `exchange` | Exchange identifier | RepositoryPersister, Persister |
| `pair` | Currency pair identifier | RepositoryPersister, Persister |

These properties serve as the basic identifiers for querying and retrieving data from the database.

Sources: [src/service/persister.ts:66-72](), [src/service/persister.ts:119-127]()

## Integration with the Overall System

The persistence layer integrates with other components of the Tribeca system:

1. **Trading Components** - Use persistence to store orders, trades, positions
2. **Market Data Components** - Persist market data for analysis and backtesting
3. **Configuration Components** - Store and retrieve system configuration
4. **Web UI** - Access persisted data through HTTP endpoints for display

For information about the messaging system that works alongside the persistence layer, see [Messaging Infrastructure](#2.3).

Sources: [src/service/persister.ts](), [src/service/web.ts]()

---

