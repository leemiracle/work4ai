<!-- source: DeepWiki mcp.deepwiki.com · repo StockSharp/StockSharp · page 6 Backtesting and Optimization · fetched 2026-11-12 -->

# Backtesting and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Storages/CacheableMarketDataStorage.cs](Algo/Storages/CacheableMarketDataStorage.cs)
- [Algo/Storages/MarketDataStorageCache.cs](Algo/Storages/MarketDataStorageCache.cs)
- [Algo/Strategies/Optimization/BaseOptimizer.cs](Algo/Strategies/Optimization/BaseOptimizer.cs)
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs](Algo/Strategies/Optimization/BruteForceOptimizer.cs)
- [Algo/Strategies/Optimization/GeneticOptimizer.cs](Algo/Strategies/Optimization/GeneticOptimizer.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



## Purpose and Scope

This page documents StockSharp's backtesting and optimization capabilities for testing trading strategies against historical data and finding optimal parameter combinations. It covers:

- Historical backtesting using `HistoryEmulationConnector` and market emulation
- Strategy optimization frameworks (`GeneticOptimizer` and `BruteForceOptimizer`)
- Performance optimization through caching and parallel execution
- Position tracking, PnL calculation, and performance metrics during backtesting

For information about strategy development and the base `Strategy` class lifecycle, see [Strategy Framework](#5.1). For details on data storage used by backtesting, see [Market Data Storage](#4.2). For information about risk management rules evaluated during backtesting, see [Position and Risk Management](#5.2).

---

## Architecture Overview

StockSharp's backtesting system replaces live market connectivity with historical data replay while maintaining the same `Strategy` API used in production trading. The optimization layer runs multiple backtesting iterations in parallel to explore parameter spaces efficiently.

**System Architecture: Backtesting and Optimization Pipeline**

```mermaid
graph TB
    subgraph "Strategy Definition"
        UserStrategy["User Strategy<br/>(Strategy subclass)"]
        Parameters["Strategy Parameters<br/>(IStrategyParam[])"]
    end
    
    subgraph "Optimization Layer"
        BaseOpt["BaseOptimizer<br/>(abstract)"]
        GeneticOpt["GeneticOptimizer<br/>(genetic algorithm)"]
        BruteForce["BruteForceOptimizer<br/>(exhaustive search)"]
        
        BaseOpt --> GeneticOpt
        BaseOpt --> BruteForce
    end
    
    subgraph "Emulation Connectors"
        HistoryConn["HistoryEmulationConnector<br/>(per iteration)"]
        EmulSettings["EmulationSettings<br/>(config)"]
    end
    
    subgraph "Market Emulation"
        HistoryAdapter["HistoryMessageAdapter<br/>(data replay)"]
        MarketEmu["MarketEmulator<br/>(order matching)"]
        EmulAdapter["EmulationMessageAdapter<br/>(latency simulation)"]
    end
    
    subgraph "Performance Tracking"
        PosManager["StrategyPositionManager<br/>(incremental position)"]
        StatManager["StatisticManager<br/>(metrics collection)"]
        PnLCalc["PnLMessageAdapter"]
        SlippageCalc["SlippageMessageAdapter"]
        LatencyCalc["LatencyMessageAdapter"]
    end
    
    subgraph "Storage & Caching"
        StorageReg["StorageRegistry<br/>(historical data)"]
        StorageCache["MarketDataStorageCache<br/>(LRU cache)"]
        AdapterCache["AdapterCache<br/>(message replay)"]
    end
    
    UserStrategy --> BaseOpt
    Parameters --> BaseOpt
    
    BaseOpt --> HistoryConn
    EmulSettings --> HistoryConn
    
    HistoryConn --> HistoryAdapter
    HistoryAdapter --> MarketEmu
    MarketEmu --> EmulAdapter
    
    EmulAdapter --> PosManager
    EmulAdapter --> PnLCalc
    EmulAdapter --> SlippageCalc
    EmulAdapter --> LatencyCalc
    
    PosManager --> StatManager
    PnLCalc --> StatManager
    SlippageCalc --> StatManager
    LatencyCalc --> StatManager
    
    StatManager --> UserStrategy
    
    StorageReg --> StorageCache
    StorageCache --> HistoryAdapter
    AdapterCache --> HistoryAdapter
    
    style BaseOpt fill:#e74c3c,color:#fff
    style HistoryConn fill:#3498db,color:#fff
    style MarketEmu fill:#9b59b6,color:#fff
    style StorageCache fill:#f39c12,color:#fff
```

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:1-518](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:1-505](), [Algo/Strategies/Strategy.cs:1-100]()

---

## Historical Backtesting

### HistoryEmulationConnector

The `HistoryEmulationConnector` replaces live exchange connectivity with historical data replay. It implements the same `IConnector` interface used in production, allowing strategies to run unchanged in backtesting mode.

**Key Components:**

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `HistoryEmulationConnector` | Main connector for historical replay | Referenced in [BaseOptimizer.cs:404-509]() |
| `HistoryMessageAdapter` | Reads historical data from storage | Referenced in [BaseOptimizer.cs:409-419]() |
| `EmulationSettings` | Configuration (speed, batch size, max iterations) | [BaseOptimizer.cs:92-109]() |
| `StorageSettings` | Storage location, format, and drive settings | [BaseOptimizer.cs:93-98]() |

**Emulation Settings:**

```mermaid
classDiagram
    class EmulationSettings {
        +int MaxMessageCount
        +int MaxIterations
        +int BatchSize
        +Load(SettingsStorage)
        +Save() SettingsStorage
    }
    
    class StorageCoreSettings {
        +IStorageRegistry StorageRegistry
        +IMarketDataDrive Drive
        +StorageFormats Format
    }
    
    class HistoryEmulationConnector {
        +EmulationSettings EmulationSettings
        +HistoryMessageAdapter HistoryMessageAdapter
        +bool StopOnSubscriptionError
        +int MaxMessageCount
        +Connect()
        +Start()
        +Suspend()
    }
    
    HistoryEmulationConnector --> EmulationSettings
    HistoryEmulationConnector --> StorageCoreSettings
    HistoryEmulationConnector --> HistoryMessageAdapter
```

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:85-99](), [Algo/Strategies/Optimization/BaseOptimizer.cs:404-423]()

### Market Emulation and Order Matching

The `MarketEmulator` component simulates order execution against historical market data, providing realistic fill behavior including partial fills, price improvements, and market impact.

**Emulation Pipeline:**

```mermaid
sequenceDiagram
    participant Strategy
    participant HistoryConn as HistoryEmulationConnector
    participant HistoryAdapter as HistoryMessageAdapter
    participant MarketEmu as MarketEmulator
    participant EmulAdapter as EmulationMessageAdapter
    
    Strategy->>HistoryConn: Connect()
    HistoryConn->>HistoryAdapter: Initialize(StartDate, StopDate)
    HistoryConn->>MarketEmu: Setup order matching
    
    loop Historical Data Replay
        HistoryAdapter->>HistoryAdapter: Load data for date
        HistoryAdapter->>MarketEmu: Market data (ticks, depth)
        MarketEmu->>MarketEmu: Update market state
        
        Strategy->>HistoryConn: RegisterOrder()
        HistoryConn->>EmulAdapter: OrderRegisterMessage
        EmulAdapter->>EmulAdapter: Apply latency delay
        EmulAdapter->>MarketEmu: Process order
        MarketEmu->>MarketEmu: Match against market
        MarketEmu-->>EmulAdapter: ExecutionMessage (fills)
        EmulAdapter-->>Strategy: OrderReceived / OwnTradeReceived
    end
    
    HistoryAdapter->>HistoryConn: Data exhausted
    HistoryConn->>Strategy: Disconnect
```

**Latency Simulation:**

The `EmulationMessageAdapter` adds configurable latency to order registration and cancellation to simulate network delays realistically.

**Sources:** Referenced in [BaseOptimizer.cs:404-509](), [Algo/Latency/LatencyMessageAdapter.cs:1-52]()

---

## Strategy Optimization

### BaseOptimizer Abstract Framework

The `BaseOptimizer` class provides common infrastructure for both genetic and brute-force optimization approaches.

**Core Architecture:**

```mermaid
classDiagram
    class BaseOptimizer {
        <<abstract>>
        +EmulationSettings EmulationSettings
        +StorageCoreSettings StorageSettings
        +MarketDataStorageCache AdapterCache
        +MarketDataStorageCache StorageCache
        +ISecurityProvider SecurityProvider
        +IPortfolioProvider PortfolioProvider
        +ChannelStates State
        +bool IsCancelled
        
        #OnStart()
        +Suspend()
        +Resume()
        +Stop()
        #TryNextRun(DateTime, DateTime, Func, Action)
        #GetProgress() int?
        #AllocateAdapterCache() MarketDataStorageCache
        #AllocateStorageCache() MarketDataStorageCache
        #FreeAdapterCache(MarketDataStorageCache)
        #FreeStorageCache(MarketDataStorageCache)
        
        +StateChanged
        +TotalProgressChanged
        +SingleProgressChanged
        +StrategyInitialized
        +ConnectorInitialized
    }
    
    class GeneticOptimizer {
        +GeneticSettings Settings
        +Start(DateTime, DateTime, Strategy, parameters, ...)
        #GetProgress() int?
    }
    
    class BruteForceOptimizer {
        +Start(DateTime, DateTime, strategies, iterationCount)
        #GetProgress() int?
    }
    
    class CacheAllocator {
        -SynchronizedQueue~MarketDataStorageCache~ _cache
        -MarketDataStorageCache _original
        +Allocate() MarketDataStorageCache
        +Free(MarketDataStorageCache)
    }
    
    BaseOptimizer <|-- GeneticOptimizer
    BaseOptimizer <|-- BruteForceOptimizer
    BaseOptimizer ..> CacheAllocator : uses
```

**Iteration Management:**

The `TryNextRun` method manages individual backtesting iterations, handling:

1. **Portfolio copying** - Each iteration gets isolated portfolio instance via `CopyPortfolioProvider`
2. **Connector creation** - New `HistoryEmulationConnector` per iteration with configured caches
3. **Strategy initialization** - Clone strategy, apply parameters, attach connector
4. **Progress tracking** - Report per-iteration and total progress
5. **Resource cleanup** - Free caches, stop connectors, collect results

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:1-518](), [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29](), [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510]()

### GeneticOptimizer

The `GeneticOptimizer` uses genetic algorithms to efficiently explore large parameter spaces. It evaluates strategy fitness across generations, using selection, crossover, and mutation to converge on optimal parameters.

**Genetic Algorithm Components:**

| Component | Class | Purpose | Reference |
|-----------|-------|---------|-----------|
| Fitness Function | `StrategyFitness` | Evaluates strategy performance using custom formula | [GeneticOptimizer.cs:12-123]() |
| Chromosome | `StrategyParametersChromosome` | Represents parameter combination | [GeneticOptimizer.cs:125-149]() |
| Termination | `MaxIterationsTermination` | Stops when iteration limit reached | [GeneticOptimizer.cs:151-160]() |
| Cache | `DynamicTuple` → `decimal` | Avoids re-running identical parameters | [GeneticOptimizer.cs:19-114]() |

**Genetic Settings:**

```mermaid
classDiagram
    class GeneticSettings {
        +int Population
        +int PopulationMax
        +int GenerationsMax
        +int GenerationsStagnation
        +decimal MutationProbability
        +decimal CrossoverProbability
        +string Fitness
        +Type Selection
        +Type Crossover
        +Type Mutation
        +Type Reinsertion
    }
    
    class GeneticOptimizer {
        +GeneticSettings Settings
        +Start(startTime, stopTime, strategy, parameters, calcFitness, selection, crossover, mutation)
        -ToFitness(formula) Func~Strategy decimal~
    }
    
    class StrategyFitness {
        -GeneticOptimizer _optimizer
        -Strategy _strategy
        -Func~Strategy decimal~ _calcFitness
        -SynchronizedDictionary _cache
        +Evaluate(IChromosome) double
    }
    
    GeneticOptimizer --> GeneticSettings : uses
    GeneticOptimizer ..> StrategyFitness : creates
```

**Fitness Evaluation:**

The fitness function evaluates strategy performance using a configurable formula compiled from strategy statistics:

```
Example: PnL / MaxDrawDown * SharpeRatio
```

The `ToFitness` method compiles the formula into a delegate that extracts values from `StatisticManager.Parameters` and evaluates the expression.

**Parameter Generation:**

For each optimizable parameter, the optimizer generates random values within configured ranges:

| Parameter Type | Generation Method | Configuration |
|---------------|-------------------|---------------|
| `decimal` | Random with step rounding | (from, to, step) |
| `int`/`long` | Random integer with step | (from, to, step) |
| `bool` | Random boolean | No config needed |
| `Unit` | Random with type-specific scaling | (from, to, step) |
| `TimeSpan` | Random time duration | (from, to, step) |
| Enumeration | Random selection from values | (values array) |

**Sources:** [Algo/Strategies/Optimization/GeneticOptimizer.cs:1-505](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:200-239](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:253-444]()

### BruteForceOptimizer

The `BruteForceOptimizer` performs exhaustive search over all parameter combinations. It's simpler than genetic optimization but guarantees finding the global optimum within the specified parameter ranges.

**Brute Force Workflow:**

```mermaid
graph LR
    Start["Start(strategies, iterationCount)"] --> Init["Initialize counters<br/>_itersCount = N<br/>_itersDone = 0"]
    Init --> Batch["Launch BatchSize<br/>parallel iterations"]
    Batch --> GetNext["tryGetNext()<br/>Get next parameter set"]
    
    GetNext -->|Has more| Clone["Clone strategy<br/>Apply parameters"]
    GetNext -->|Exhausted| Wait["Wait for<br/>all iterations"]
    
    Clone --> Run["TryNextRun()<br/>Execute backtest"]
    Run --> Progress["Update progress<br/>_itersDone++"]
    Progress --> Free["Free caches"]
    Free --> GetNext
    
    Wait --> Complete["All iterations done<br/>RaiseStopped()"]
    
    style Start fill:#3498db,color:#fff
    style Complete fill:#27ae60,color:#fff
```

**Key Features:**

- **Parallel execution** - Runs `BatchSize` strategies simultaneously (configured in `EmulationSettings`)
- **Progress tracking** - Reports `_itersDone / _itersCount` percentage
- **Early termination** - Respects `MaxIterations` limit if set
- **Synchronization** - Uses `leftSync` lock to safely coordinate parallel iterations

**Sources:** [Algo/Strategies/Optimization/BruteForceOptimizer.cs:1-127](), [Algo/Strategies/Optimization/BruteForceOptimizer.cs:76-127]()

---

## Performance Optimization

### Storage Caching System

Backtesting performance is heavily dependent on I/O efficiency when loading historical data. StockSharp uses a two-tier caching strategy to minimize disk access.

**Cache Architecture:**

```mermaid
graph TB
    subgraph "Cache Tier 1: MarketDataStorageCache"
        Cache["MarketDataStorageCache<br/>(LRU, 1000 entries)"]
        CacheKey["Key: (SecurityId, DataType, Date)"]
        CacheData["Value: (lastAccess, Message[])"]
    end
    
    subgraph "Cache Tier 2: Per-Adapter Instance"
        AdapterCache["AdapterCache<br/>(replay optimization)"]
        StorageCache["StorageCache<br/>(data read optimization)"]
    end
    
    subgraph "Cache Allocation Pool"
        Allocator["CacheAllocator<br/>(capacity = 10)"]
        Pool["SynchronizedQueue<br/>of cache instances"]
    end
    
    subgraph "Storage Layer"
        Storage["IMarketDataStorage"]
        Cacheable["CacheableMarketDataStorage<br/>(wrapper)"]
        Drive["LocalMarketDataDrive"]
    end
    
    Optimizer["BaseOptimizer"] --> Allocator
    Allocator --> Pool
    Pool --> AdapterCache
    Pool --> StorageCache
    
    Cacheable --> Cache
    Cache -->|miss| Storage
    Storage --> Drive
    
    AdapterCache --> Cacheable
    StorageCache --> Cacheable
    
    style Cache fill:#f39c12,color:#fff
    style Allocator fill:#3498db,color:#fff
```

**MarketDataStorageCache:**

The `MarketDataStorageCache` implements an LRU (Least Recently Used) cache with configurable capacity (default 1000 entries). When the cache is full, it removes the 500 oldest accessed entries.

**Cache Key Structure:**

```
(SecurityId securityId, DataType dataType, DateTime date)
```

**Cache Allocation:**

The `CacheAllocator` private class in `BaseOptimizer` pools cache instances for reuse across iterations:

- Pre-allocates 10 cache instances at startup by cloning the original
- `Allocate()` - Returns cached instance or creates new clone if pool empty
- `Free()` - Returns instance to pool for reuse

**Sources:** [Algo/Storages/MarketDataStorageCache.cs:1-67](), [Algo/Storages/CacheableMarketDataStorage.cs:1-30](), [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29](), [Algo/Strategies/Optimization/BaseOptimizer.cs:138-163]()

### Parallel Execution Strategy

**Batch Processing Model:**

```mermaid
sequenceDiagram
    participant Optimizer as BaseOptimizer
    participant Main as Main Thread
    participant Worker1 as Worker Thread 1
    participant Worker2 as Worker Thread 2
    participant WorkerN as Worker Thread N
    
    Main->>Optimizer: Start()
    Optimizer->>Optimizer: OnStart()<br/>Initialize state
    
    par Batch Size = N
        Optimizer->>Worker1: TryNextRun(iteration 1)
        Optimizer->>Worker2: TryNextRun(iteration 2)
        Optimizer->>WorkerN: TryNextRun(iteration N)
    end
    
    Worker1->>Worker1: AllocateAdapterCache()
    Worker1->>Worker1: Execute backtest
    Worker1->>Optimizer: SingleProgressChanged (0-100%)
    Worker1->>Worker1: FreeAdapterCache()
    Worker1->>Optimizer: iterationFinished callback
    Optimizer->>Worker1: TryNextRun(iteration N+1)
    
    Worker2->>Worker2: Execute iteration 2
    WorkerN->>WorkerN: Execute iteration N
    
    Note over Optimizer: All iterations complete
    Optimizer->>Main: RaiseStopped()
```

**Thread Safety Mechanisms:**

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| `_sync` lock | Protects shared state | [BaseOptimizer.cs:74](), [BaseOptimizer.cs:253-268]() |
| `_startedConnectors` | Tracks active iterations | [BaseOptimizer.cs:62-64](), [BaseOptimizer.cs:424]() |
| `_leftIterLock` | Coordinates iteration counting | Referenced in [GeneticOptimizer.cs:65-73]() |
| `CacheAllocator` queues | Thread-safe cache pooling | [BaseOptimizer.cs:12-27]() |

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:252-290](), [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510](), [Algo/Strategies/Optimization/BruteForceOptimizer.cs:98-127]()

---

## Position and PnL Tracking

### StrategyPositionManager

The `StrategyPositionManager` provides O(1) incremental position and aggregate calculation for backtesting. It maintains per-position state and updates incrementally as orders execute, avoiding expensive rescans.

**Position Tracking Architecture:**

```mermaid
classDiagram
    class StrategyPositionManager {
        -Dictionary~(SecurityId, Portfolio), Position~ _positions
        -Dictionary~long, OrderExecInfo~ _orderExecInfos
        -Dictionary~long, OrderTrack~ _orderTracks
        -Dictionary~(SecurityId, Portfolio), PosAgg~ _posAggs
        -Dictionary~SecurityId, decimal~ _lastPrices
        
        +ProcessOrder(Order) OrderResults
        +UpdateCurrentPrice(SecurityId, decimal, DateTimeOffset, DateTimeOffset)
        +TryGetPosition(Security, Portfolio) Position
        +SetPosition(Security, Portfolio, decimal, DateTimeOffset)
        +Reset()
        
        +PositionProcessed
    }
    
    class OrderExecInfo {
        +decimal MatchedVolume
        +decimal Cost
        +decimal Commission
    }
    
    class OrderTrack {
        +decimal LastBalance
        +bool Active
    }
    
    class PosAgg {
        +decimal BlockedBuy
        +decimal BlockedSell
        +int BuyCount
        +int SellCount
    }
    
    class Position {
        +decimal? CurrentValue
        +decimal? AveragePrice
        +decimal? RealizedPnL
        +decimal? Commission
        +decimal? BlockedValue
        +int? BuyOrdersCount
        +int? SellOrdersCount
        +decimal? CurrentPrice
    }
    
    StrategyPositionManager --> OrderExecInfo : tracks executions
    StrategyPositionManager --> OrderTrack : tracks order state
    StrategyPositionManager --> PosAgg : caches aggregates
    StrategyPositionManager --> Position : emits updates
```

**Incremental Calculation Algorithm:**

The manager tracks three types of information per order:

1. **OrderExecInfo** - Cumulative execution data (matched volume, cost, commission)
2. **OrderTrack** - Current balance and active state for aggregate calculations
3. **PosAgg** - Cached blocked volume and order count totals per position

**Order Processing Flow:**

```mermaid
graph TB
    Start["ProcessOrder(Order)"] --> Validate["Validate:<br/>TransactionId > 0<br/>Balance ≥ 0<br/>Volume > 0"]
    Validate -->|Invalid| Return1["Return InvalidStatus"]
    Validate -->|Valid| GetPos["GetOrCreate(Position)"]
    
    GetPos --> UpdateAgg1["UpdateAggregates()<br/>(before fill)"]
    UpdateAgg1 --> CheckExec["Check for new<br/>executions"]
    
    CheckExec -->|None| UpdateAgg2["UpdateAggregates()<br/>(after state change)"]
    CheckExec -->|Has fills| CalcDelta["Calculate delta:<br/>matchedAbs - oldMatched"]
    
    CalcDelta --> GetPrice["Determine price:<br/>1. AveragePrice<br/>2. Price<br/>3. Last market price"]
    GetPrice -->|No price| Return2["Return NoMarketPrice"]
    GetPrice -->|Has price| CalcCost["Calculate cost delta"]
    
    CalcCost --> UpdatePos["Update position:<br/>- CurrentValue<br/>- AveragePrice<br/>- RealizedPnL"]
    UpdatePos --> UpdateComm["Update commission"]
    UpdateComm --> UpdateAgg2
    
    UpdateAgg2 --> Cleanup["Cleanup if Done:<br/>Remove from tracking"]
    Cleanup --> Emit["Emit PositionProcessed"]
    Emit --> ReturnOK["Return OK"]
    
    style GetPrice fill:#f39c12,color:#fff
    style UpdatePos fill:#3498db,color:#fff
```

**Blocked Volume Calculation:**

The `UpdateAggregates` method incrementally maintains blocked volume and order counts:

- Tracks last known balance for each active order
- Updates aggregates only when balance changes or state transitions
- Handles order activation, partial fills, and cancellations in O(1) time
- Cleans up tracking data when orders reach terminal state

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:1-495](), [Algo/Strategies/StrategyPositionManager.cs:17-65](), [Algo/Strategies/StrategyPositionManager.cs:287-455](), [Algo/Strategies/StrategyPositionManager.cs:188-280]()

### PnL and Performance Metrics

During backtesting, several message adapters inject financial metrics into the execution pipeline:

**Metric Calculation Pipeline:**

```mermaid
graph LR
    subgraph "Outbound (from emulator)"
        Exec["ExecutionMessage<br/>(fills)"]
    end
    
    subgraph "Adapter Chain"
        Comm["CommissionMessageAdapter<br/>Calculate commission"]
        Latency["LatencyMessageAdapter<br/>Measure latency"]
        Slippage["SlippageMessageAdapter<br/>Calculate slippage"]
        PnL["PnLMessageAdapter<br/>Calculate PnL"]
    end
    
    subgraph "Strategy Layer"
        PosMgr["StrategyPositionManager<br/>Update position"]
        StatMgr["StatisticManager<br/>Aggregate metrics"]
    end
    
    Exec --> Comm
    Comm --> Latency
    Latency --> Slippage
    Slippage --> PnL
    PnL --> PosMgr
    PosMgr --> StatMgr
    
    style Comm fill:#3498db,color:#fff
    style PnL fill:#e74c3c,color:#fff
    style StatMgr fill:#27ae60,color:#fff
```

**Adapter Implementations:**

| Adapter | Calculation | Input Message Field | Output Message Field | Reference |
|---------|-------------|---------------------|---------------------|-----------|
| `CommissionMessageAdapter` | Commission per trade | Order details | `ExecutionMessage.Commission` | [Algo/Commissions/CommissionMessageAdapter.cs:1-39]() |
| `LatencyMessageAdapter` | Registration delay | Local vs Server time | `ExecutionMessage.Latency` | [Algo/Latency/LatencyMessageAdapter.cs:1-52]() |
| `SlippageMessageAdapter` | Price vs expected | Order price, fill price | `ExecutionMessage.Slippage` | [Algo/Slippage/SlippageMessageAdapter.cs:1-44]() |
| `PnLMessageAdapter` | Realized/unrealized PnL | Position, market data | `ExecutionMessage.PnL`, `PositionChangeMessage` | [Algo/PnL/PnLMessageAdapter.cs:1-58]() |

**Strategy Statistics Collection:**

The `Strategy` class exposes aggregated metrics updated by `StrategyPositionManager`:

```
Strategy Properties:
- PnL (aggregate from PnLManager)
- Slippage (total slippage)
- Commission (total commission)
- Latency (total latency)
- Position (current position value)
```

These values are continuously updated during backtesting and used by the optimizer's fitness function to evaluate strategy performance.

**Sources:** [Algo/Commissions/CommissionMessageAdapter.cs:1-39](), [Algo/Latency/LatencyMessageAdapter.cs:1-52](), [Algo/Slippage/SlippageMessageAdapter.cs:1-44](), [Algo/PnL/PnLMessageAdapter.cs:1-58](), [Algo/Strategies/Strategy.cs:500-600](), [Algo/Strategies/Strategy_Positions.cs:44-51]()

---

## Usage Examples

### Basic Backtesting

```csharp
// Referenced pattern from BaseOptimizer.TryNextRun
// Create emulation connector
var connector = new HistoryEmulationConnector(
    securityProvider, 
    portfolioProvider, 
    exchangeInfoProvider, 
    storageRegistry)
{
    HistoryMessageAdapter =
    {
        StartDate = startTime,
        StopDate = stopTime,
        Drive = drive,
        StorageFormat = StorageFormats.Binary,
    }
};

// Attach strategy
strategy.Connector = connector;
strategy.Start();

// Start emulation
connector.Connect();
connector.Start();

// Wait for completion via StateChanged event
```

### Genetic Optimization

```csharp
// Referenced pattern from GeneticOptimizer.Start
var optimizer = new GeneticOptimizer(
    securityProvider, 
    portfolioProvider, 
    storageRegistry);

optimizer.Settings.Population = 100;
optimizer.Settings.GenerationsMax = 50;
optimizer.Settings.Fitness = "PnL / MaxDrawDown";

var parameters = new[]
{
    (strategy.Parameters["Period"], from: 10, to: 50, step: 5, values: null),
    (strategy.Parameters["StopLoss"], from: 0.01m, to: 0.05m, step: 0.01m, values: null),
};

optimizer.Start(startTime, stopTime, strategy, parameters);

// Monitor progress
optimizer.TotalProgressChanged += (percent, elapsed, remaining) =>
{
    Console.WriteLine($"Progress: {percent}% ({elapsed} elapsed, {remaining} remaining)");
};

optimizer.SingleProgressChanged += (strategy, parameters, percent) =>
{
    Console.WriteLine($"Iteration progress: {percent}%");
};
```

### Brute Force Optimization

```csharp
// Referenced pattern from BruteForceOptimizer.Start
var optimizer = new BruteForceOptimizer(
    securityProvider, 
    portfolioProvider, 
    storageRegistry);

optimizer.EmulationSettings.BatchSize = 8; // Parallel iterations

var strategies = GenerateParameterCombinations(baseStrategy, parameters);
var iterationCount = strategies.Count();

optimizer.Start(startTime, stopTime, strategies, iterationCount);
```

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:242-444](), [Algo/Strategies/Optimization/BruteForceOptimizer.cs:48-127]()

---

## Performance Considerations

### Cache Configuration

**Optimal Settings:**

| Setting | Default | Recommendation | Trade-off |
|---------|---------|----------------|-----------|
| `MarketDataStorageCache.Limit` | 1000 | 2000-5000 for large datasets | Memory vs. I/O speed |
| `EmulationSettings.BatchSize` | (varies) | CPU core count | CPU utilization vs. memory |
| `CacheAllocator` capacity | 10 | BatchSize + 2 | Memory vs. allocation overhead |

**Memory Footprint Estimation:**

```
Per-cache memory ≈ Limit × AvgMessagesPerDay × MessageSize
Example: 1000 × 1000 messages × 100 bytes ≈ 95 MB per cache instance
Total = BatchSize × 2 caches × 95 MB = ~1.5 GB for BatchSize=8
```

### Optimization Strategy Selection

**When to Use Each Optimizer:**

| Optimizer | Best For | Parameter Space Size | Time to Solution |
|-----------|----------|---------------------|------------------|
| `BruteForceOptimizer` | Small parameter spaces (<1000 combinations) | Exact | Predictable (N iterations) |
| `GeneticOptimizer` | Large parameter spaces (>10,000 combinations) | Heuristic | Depends on convergence |

**Sources:** [Algo/Storages/MarketDataStorageCache.cs:10-67](), [Algo/Strategies/Optimization/BaseOptimizer.cs:10-163]()

---

## Testing and Validation

The test suite in `StrategyPositionManagerTests` demonstrates expected behavior:

**Test Coverage:**

| Test | Validates | Reference |
|------|-----------|-----------|
| `IncrementalAveragePnLCommissionFlow` | Partial fills, average price, realized PnL | [Tests/StrategyPositionManagerTests.cs:45-173]() |
| `ShortPositionFlow` | Short selling, cover trades | [Tests/StrategyPositionManagerTests.cs:176-220]() |
| `BlockedVolumeAndOrderCounts` | Aggregate calculation, cancellations | [Tests/StrategyPositionManagerTests.cs:223-306]() |
| `CurrentPriceUpdate` | Market price tracking | [Tests/StrategyPositionManagerTests.cs:309-338]() |
| `MultiplePositions` | Concurrent position tracking | [Tests/StrategyPositionManagerTests.cs:341-458]() |

**Sources:** [Tests/StrategyPositionManagerTests.cs:1-495]()

---

