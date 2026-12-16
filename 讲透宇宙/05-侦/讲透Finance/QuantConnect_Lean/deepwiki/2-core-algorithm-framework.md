<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 2 Core Algorithm Framework · fetched 2026-11-12 -->

# Core Algorithm Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Util/CashAmountUtil.cs](Common/Util/CashAmountUtil.cs)
- [Engine/AlgorithmManager.cs](Engine/AlgorithmManager.cs)
- [Engine/Engine.cs](Engine/Engine.cs)
- [Engine/Results/BacktestingResultHandler.cs](Engine/Results/BacktestingResultHandler.cs)
- [Engine/Results/BaseResultsHandler.cs](Engine/Results/BaseResultsHandler.cs)
- [Engine/Results/IResultHandler.cs](Engine/Results/IResultHandler.cs)
- [Engine/Results/LiveTradingResultHandler.cs](Engine/Results/LiveTradingResultHandler.cs)
- [Engine/Setup/BacktestingSetupHandler.cs](Engine/Setup/BacktestingSetupHandler.cs)
- [Engine/Setup/BaseSetupHandler.cs](Engine/Setup/BaseSetupHandler.cs)
- [Engine/Setup/BrokerageSetupHandler.cs](Engine/Setup/BrokerageSetupHandler.cs)
- [Engine/Setup/ConsoleSetupHandler.cs](Engine/Setup/ConsoleSetupHandler.cs)
- [Engine/Setup/ISetupHandler.cs](Engine/Setup/ISetupHandler.cs)
- [Tests/Common/AlgorithmConfigurationTests.cs](Tests/Common/AlgorithmConfigurationTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)

</details>



## Purpose and Scope

This document provides an overview of the Core Algorithm Framework in LEAN, which serves as the foundation for all trading algorithms. The framework centers on the `QCAlgorithm` base class and defines the structure, lifecycle, and extension points available to algorithm developers.

This page introduces the high-level architecture and components. For detailed information on specific topics, see:
- [QCAlgorithm Class](#2.1) — Detailed lifecycle methods, properties, and core functionality
- [Python Integration](#2.2) — Python.NET bridge and Python-specific implementation details
- [Indicators Framework](#2.3) — Technical indicators and option Greeks
- [Algorithm Framework](#2.4) — Modular Alpha, Portfolio, Execution, and Risk models
- [Event Scheduling](#2.5) — Time-based event scheduling system
- [Historical Data Access](#2.6) — History providers and data warmup mechanisms
- [Example and Template Algorithms](#2.7) — Survey of C# and Python example and template algorithms

For information about data management and universe selection, see [Data System](#4) and [Universe Selection](#4.3).

---

## QCAlgorithm Base Class Architecture

The `QCAlgorithm` class ([Algorithm/QCAlgorithm.cs:70]()) is the central class that all trading algorithms inherit from. It implements the `IAlgorithm` interface ([Common/Interfaces/IAlgorithm.cs:51]()) and provides a comprehensive API for algorithm development.

### Core Class Structure

```mermaid
graph TB
    IAlgorithm["IAlgorithm Interface"]
    QCAlgorithm["QCAlgorithm Base Class<br/>(MarshalByRefObject)"]
    UserAlgorithm["User Algorithm<br/>(C# or Python)"]
    
    subgraph "Core Managers"
        Securities["SecurityManager<br/>Securities"]
        Portfolio["SecurityPortfolioManager<br/>Portfolio"]
        Transactions["SecurityTransactionManager<br/>Transactions"]
        SubscriptionManager["SubscriptionManager"]
        UniverseManager["UniverseManager"]
    end
    
    subgraph "Framework Models"
        Alpha["IAlphaModel<br/>SetAlpha()"]
        PortfolioConstruction["IPortfolioConstructionModel<br/>SetPortfolioConstruction()"]
        Execution["IExecutionModel<br/>SetExecution()"]
        Risk["IRiskManagementModel<br/>SetRiskManagement()"]
        UniverseSelection["IUniverseSelectionModel<br/>SetUniverseSelection()"]
    end
    
    subgraph "Support Systems"
        Schedule["ScheduleManager<br/>Schedule"]
        Indicators["Technical Indicators<br/>CandlestickPatterns"]
        HistoryProvider["IHistoryProvider<br/>History()"]
        Notify["NotificationManager<br/>Notify"]
    end
    
    IAlgorithm --> QCAlgorithm
    QCAlgorithm --> UserAlgorithm
    QCAlgorithm --> Securities
    QCAlgorithm --> Portfolio
    QCAlgorithm --> Transactions
    QCAlgorithm --> SubscriptionManager
    QCAlgorithm --> UniverseManager
    QCAlgorithm --> Alpha
    QCAlgorithm --> PortfolioConstruction
    QCAlgorithm --> Execution
    QCAlgorithm --> Risk
    QCAlgorithm --> UniverseSelection
    QCAlgorithm --> Schedule
    QCAlgorithm --> Indicators
    QCAlgorithm --> HistoryProvider
    QCAlgorithm --> Notify
```

**QCAlgorithm Core Components and Their Relationships**

Sources: [Algorithm/QCAlgorithm.cs:70-250](), [Common/Interfaces/IAlgorithm.cs:51-199]()

### Key Properties and Managers

| Property | Type | Purpose |
|----------|------|---------|
| `Securities` | `SecurityManager` | Collection of all securities (stocks, options, futures, etc.) |
| `Portfolio` | `SecurityPortfolioManager` | Portfolio holdings, cash, and performance tracking |
| `Transactions` | `SecurityTransactionManager` | Order management and execution tracking |
| `SubscriptionManager` | `SubscriptionManager` | Data subscription configuration and management |
| `UniverseManager` | `UniverseManager` | Dynamic security universe management |
| `Schedule` | `ScheduleManager` | Event scheduling with `DateRules` and `TimeRules` |
| `HistoryProvider` | `IHistoryProvider` | Historical data access for warmup and analysis |
| `BrokerageModel` | `IBrokerageModel` | Brokerage-specific behavior (fees, fills, margins) |

Sources: [Algorithm/QCAlgorithm.cs:263-498]()

---

## Algorithm Lifecycle

The algorithm lifecycle consists of distinct phases orchestrated by the LEAN engine through setup handlers and the algorithm manager.

### Lifecycle Flow Diagram

```mermaid
sequenceDiagram
    participant SetupHandler as "ISetupHandler"
    participant Engine as "LEAN Engine"
    participant Algorithm as "QCAlgorithm"
    participant AlgorithmManager as "AlgorithmManager"
    participant DataFeed as "IDataFeed"
    
    Note over SetupHandler,Algorithm: Initialization Phase
    SetupHandler->>Algorithm: CreateAlgorithmInstance()
    SetupHandler->>Algorithm: SetBrokerageModel()
    SetupHandler->>Algorithm: SetParameters()
    SetupHandler->>Algorithm: Initialize()
    SetupHandler->>Algorithm: PostInitialize()
    Algorithm->>Algorithm: Setup subscriptions, universes, framework models
    
    Note over SetupHandler,DataFeed: Warmup Phase (Optional)
    SetupHandler->>Algorithm: TryGetWarmupHistoryStartTime()
    SetupHandler->>DataFeed: Request historical data
    DataFeed->>Algorithm: Feed warmup data
    Algorithm->>Algorithm: Update indicators
    SetupHandler->>Algorithm: OnWarmupFinished()
    Algorithm->>Algorithm: SetFinishedWarmingUp()
    
    Note over Engine,DataFeed: Main Execution Phase
    Engine->>AlgorithmManager: Run()
    loop For Each TimeSlice
        DataFeed->>AlgorithmManager: Provide TimeSlice
        AlgorithmManager->>Algorithm: Set Time and CurrentSlice
        AlgorithmManager->>Algorithm: ProcessSecurityChanges()
        AlgorithmManager->>Algorithm: Update Security Prices
        AlgorithmManager->>Algorithm: OnData(Slice)
        opt Framework Models
            AlgorithmManager->>Algorithm: OnFrameworkData(Slice)
        end
        Algorithm->>Algorithm: User trading logic
        AlgorithmManager->>Algorithm: OnEndOfTimeStep()
    end
    
    Note over Engine,Algorithm: Termination Phase
    AlgorithmManager->>Algorithm: OnEndOfAlgorithm()
    Engine->>Engine: Generate final statistics
```

**Algorithm Execution Lifecycle from Initialization to Termination**

Sources: [Engine/Setup/BrokerageSetupHandler.cs:148-327](), [Engine/Setup/BacktestingSetupHandler.cs:136-238](), [Engine/AlgorithmManager.cs:120-158]()

### Lifecycle Methods

#### 1. Initialization Methods

`Initialize()`
- User-defined entry point where algorithm setup occurs.
- Add securities, set dates, configure universe selection.
- Must be overridden; throws exception if not implemented.
- Called once at algorithm startup.

`PostInitialize()`
- Called after `Initialize()` by setup handlers.
- Validates algorithm configuration (start/end dates).
- Configures framework model rebalancing settings.
- Sets up benchmark if not already defined.

Sources: [Algorithm/QCAlgorithm.cs:760-828]()

#### 2. Data Event Handlers

`OnData(Slice slice)`
- Primary event handler called for each time slice.
- Receives consolidated market data for all subscriptions.
- User implements trading logic here.
- Called by `AlgorithmManager` during main execution loop.

`OnSecuritiesChanged(SecurityChanges changes)`
- Called when universe selection adds or removes securities.
- Provides notification of securities added and removed.
- Used to initialize indicators or adjust portfolio.

Sources: [Algorithm/QCAlgorithm.cs:140-145](), [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:51-70]()

#### 3. Warmup Methods

`SetWarmup(TimeSpan timeSpan)` / `SetWarmup(int barCount, Resolution? resolution)`
- Configure warmup period for indicator initialization.
- Historical data fed before live/backtest execution begins.
- Prevents indicators from having insufficient data.

`OnWarmupFinished()`
- Called when warmup phase completes.
- Algorithm can perform post-warmup initialization.
- `IsWarmingUp` property set to false.

Sources: [Algorithm/QCAlgorithm.cs:150-152]()

#### 4. Termination Methods

`OnEndOfAlgorithm()`
- Called once when algorithm execution completes.
- Perform final cleanup, logging, or analysis.
- Access final portfolio state and statistics.

`OnEndOfTimeStep()`
- Called at the end of each time step.
- Used for non-time-critical operations.
- Framework models execute before this method.

Sources: [Algorithm/QCAlgorithm.cs:760-828]()

---

## Language Support: C# and Python

LEAN supports both C# and Python algorithms through a unified architecture. Python algorithms execute via Python.NET, which provides bidirectional interoperability with the C# engine.

### Language Integration Architecture

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        CSharpAlgo["C# Algorithm<br/>class MyAlgo : QCAlgorithm"]
        PythonAlgo["Python Algorithm<br/>class MyAlgo(QCAlgorithm)"]
    end
    
    subgraph "Wrapper Layer"
        AlgorithmPythonWrapper["AlgorithmPythonWrapper<br/>BasePythonWrapper&lt;IAlgorithm&gt;"]
        BaseAlgorithm["_baseAlgorithm<br/>(QCAlgorithm)"]
    end
    
    subgraph "Core Framework"
        IAlgorithm["IAlgorithm Interface"]
        QCAlgorithm["QCAlgorithm Base Class<br/>(C# Implementation)"]
    end
    
    subgraph "Python.NET Bridge"
        PythonNet["Python.NET<br/>pythonnet"]
        AlgorithmImports["AlgorithmImports.py<br/>from AlgorithmImports import *"]
        PythonEngine["Python Engine<br/>GIL Management"]
    end
    
    subgraph "LEAN Engine"
        Engine["LEAN Engine<br/>(C# Core)"]
        AlgorithmManager["AlgorithmManager"]
        Loader["Loader<br/>TryCreateAlgorithmInstance()"]
    end
    
    CSharpAlgo --> QCAlgorithm
    PythonAlgo --> AlgorithmImports
    AlgorithmImports --> QCAlgorithm
    PythonAlgo --> AlgorithmPythonWrapper
    AlgorithmPythonWrapper --> BaseAlgorithm
    BaseAlgorithm --> QCAlgorithm
    QCAlgorithm --> IAlgorithm
    AlgorithmPythonWrapper --> IAlgorithm
    PythonNet --> AlgorithmImports
    PythonNet --> AlgorithmPythonWrapper
    PythonEngine --> PythonNet
    Loader --> CSharpAlgo
    Loader --> AlgorithmPythonWrapper
    Engine --> Loader
    AlgorithmManager --> IAlgorithm
```

**C# and Python Algorithm Integration via Python.NET**

Sources: [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:44-189](), [AlgorithmFactory/Loader.cs:32-111]()

### C# Algorithms

C# algorithms directly inherit from `QCAlgorithm`:

```csharp
public class MyAlgorithm : QCAlgorithm
{
    public override void Initialize() { }
    public override void OnData(Slice slice) { }
}
```

- Compiled into .NET assemblies.
- Direct method invocation (no wrapper overhead).
- Full C# language features and IDE support.
- Located in `Algorithm.CSharp` project.

### Python Algorithms

Python algorithms use `AlgorithmPythonWrapper` for integration:

```python
from AlgorithmImports import *

class MyAlgorithm(QCAlgorithm):
    def Initialize(self):
        pass
    
    def OnData(self, slice):
        pass
```

Key components:
- **AlgorithmPythonWrapper** ([AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:49]()): Wraps Python algorithm to implement `IAlgorithm`.
- **AlgorithmImports.py**: Provides access to all LEAN types.
- **_baseAlgorithm**: Internal C# `QCAlgorithm` instance for engine interactions.
- **Method caching**: Frequently-called methods cached to avoid lookup overhead ([AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:51-70]()).

Sources: [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:88-189]()

---

## Framework Model System

The Algorithm Framework provides a modular architecture for separating concerns in algorithm design. Algorithms can compose behavior by setting individual models.

### Framework Models Overview

```mermaid
graph LR
    subgraph "Framework Pipeline"
        Alpha["Alpha Model<br/>IAlphaModel<br/>Generate Insights"]
        Portfolio["Portfolio Construction<br/>IPortfolioConstructionModel<br/>Convert to Targets"]
        Execution["Execution Model<br/>IExecutionModel<br/>Execute Orders"]
        Risk["Risk Management<br/>IRiskManagementModel<br/>Monitor Risk"]
    end
    
    subgraph "Universe Selection"
        Universe["Universe Selection<br/>IUniverseSelectionModel<br/>Dynamic Securities"]
    end
    
    subgraph "Algorithm Framework Methods"
        SetAlpha["SetAlpha()"]
        SetPortfolio["SetPortfolioConstruction()"]
        SetExecution["SetExecution()"]
        SetRisk["SetRiskManagement()"]
        SetUniverse["SetUniverseSelection()"]
    end
    
    Universe --> Alpha
    Alpha --> Portfolio
    Portfolio --> Execution
    Execution --> Risk
    
    SetAlpha --> Alpha
    SetPortfolio --> Portfolio
    SetExecution --> Execution
    SetRisk --> Risk
    SetUniverse --> Universe
```

**Algorithm Framework Model Pipeline and Configuration Methods**

Sources: [Algorithm/QCAlgorithm.cs:45-50]()

### Model Configuration Methods

| Method | Purpose | Default |
|--------|---------|---------|
| `SetAlpha()` | Configure insight generation strategy | `NullAlphaModel` |
| `SetPortfolioConstruction()` | Convert insights to portfolio targets | `NullPortfolioConstructionModel` |
| `SetExecution()` | Execute portfolio targets as orders | `ImmediateExecutionModel` |
| `SetRiskManagement()` | Monitor and manage risk | `NullRiskManagementModel` |
| `SetUniverseSelection()` | Define dynamic security universe | `NullUniverseSelectionModel` |

Each model can be implemented in C# or Python and swapped independently. See [Algorithm Framework](#2.4) for detailed model architecture.

Sources: [Algorithm/QCAlgorithm.cs:45-50]()

---

## Core Extension Points

The `QCAlgorithm` class provides numerous extension points for customization:

### Security Initialization

`SecurityInitializer`
- Customize how new securities are initialized.
- Set models (fee, fill, slippage, settlement).
- Default: `BrokerageModelSecurityInitializer`.

Sources: [Algorithm/QCAlgorithm.cs:147-148]()

### Brokerage Model

`SetBrokerageModel(IBrokerageModel model)`
- Define brokerage-specific behavior.
- Affects fees, fills, margin requirements, shortability.
- Examples: `DefaultBrokerageModel`, `InteractiveBrokersBrokerageModel`.

Sources: [Algorithm/QCAlgorithm.cs:122-123]()

### Custom Data Types

`AddData<T>(string ticker, Resolution resolution)`
- Subscribe to custom data sources.
- Python: `AddData(PyObject type, string ticker, Resolution resolution)`.
- Supports user-defined data types inheriting from `BaseData`.

Sources: [Algorithm/QCAlgorithm.cs:147-148]()

### Event Handlers

The algorithm can override numerous event handlers:

| Event Handler | Triggered When |
|--------------|----------------|
| `OnData(Slice)` | New market data arrives |
| `OnOrderEvent(OrderEvent)` | Order status changes (fills, cancellations) |
| `OnSecuritiesChanged(SecurityChanges)` | Universe adds/removes securities |
| `OnEndOfDay()` | Trading day ends |
| `OnEndOfDay(Symbol)` | Trading day ends for specific symbol |
| `OnMarginCall(List<SubmitOrderRequest>)` | Margin call occurs |
| `OnAssignmentOrderEvent(OrderEvent)` | Options assignment occurs |
| `OnBrokerageMessage(BrokerageMessageEvent)` | Brokerage sends message |

Sources: [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:51-70](), [Common/Interfaces/IAlgorithm.cs:51-199]()

---

## Engine Integration

The `QCAlgorithm` instance is managed by the LEAN engine through various handlers and managers:

### Engine Integration Points

```mermaid
graph TB
    subgraph "Setup Phase"
        SetupHandler["ISetupHandler<br/>BacktestingSetupHandler<br/>BrokerageSetupHandler"]
        Loader["Loader<br/>TryCreateAlgorithmInstance()"]
    end
    
    subgraph "Execution Phase"
        AlgorithmManager["AlgorithmManager<br/>Run()"]
        DataFeed["IDataFeed<br/>TimeSlice Provider"]
        TransactionHandler["ITransactionHandler<br/>BrokerageTransactionHandler"]
        RealTimeHandler["IRealTimeHandler<br/>Schedule Events"]
    end
    
    subgraph "Algorithm Instance"
        QCAlgorithmInstance["QCAlgorithm<br/>User Algorithm"]
    end
    
    SetupHandler --> Loader
    Loader --> QCAlgorithmInstance
    SetupHandler --> QCAlgorithmInstance
    AlgorithmManager --> QCAlgorithmInstance
    DataFeed --> AlgorithmManager
    TransactionHandler --> QCAlgorithmInstance
    RealTimeHandler --> QCAlgorithmInstance
```

**LEAN Engine Components Interacting with QCAlgorithm**

### Handler Responsibilities

- **ISetupHandler**: Creates and initializes the algorithm instance.
  - `BacktestingSetupHandler` for backtests ([Engine/Setup/BacktestingSetupHandler.cs:34]()).
  - `BrokerageSetupHandler` for live trading ([Engine/Setup/BrokerageSetupHandler.cs:41]()).
- **AlgorithmManager**: Orchestrates algorithm execution loop ([Engine/AlgorithmManager.cs:47]()).
  - Provides time slices to algorithm.
  - Calls `OnData()` and framework methods.
  - Manages security changes and corporate actions.
- **ITransactionHandler**: Processes orders submitted by algorithm.
  - `BrokerageTransactionHandler` manages order lifecycle.
  - Fires `OnOrderEvent()` callbacks.
- **IRealTimeHandler**: Manages scheduled events.
  - Executes scheduled events defined via `Schedule`.
  - Triggers time-based callbacks.

Sources: [Engine/Engine.cs:119-140](), [Engine/AlgorithmManager.cs:120-158](), [Engine/Setup/ISetupHandler.cs:1-29]()

---

## Algorithm Loading and Instantiation

The `Loader` class ([AlgorithmFactory/Loader.cs:37]()) handles algorithm instantiation:

### Loading Process

1. **Assembly Loading**: Load algorithm assembly from disk.
2. **Type Discovery**: Find types implementing `IAlgorithm`.
3. **Instantiation**: Create instance with timeout protection via `Isolator`.
4. **Wrapper Creation**: For Python, wrap in `AlgorithmPythonWrapper`.

```mermaid
graph TB
    Loader["Loader<br/>TryCreateAlgorithmInstance()"]
    Isolator["Isolator<br/>Timeout Protection"]
    
    subgraph "C# Path"
        CSharpAssembly["Load .NET Assembly"]
        CSharpTypes["Find IAlgorithm Types"]
        CSharpInstance["Instantiate Algorithm"]
    end
    
    subgraph "Python Path"
        PythonModule["Import Python Module<br/>Py.Import()"]
        PythonTypes["Find QCAlgorithm Derivatives"]
        PythonWrapper["Create AlgorithmPythonWrapper"]
        PythonInstance["SetPythonInstance()"]
    end
    
    Loader --> Isolator
    Isolator --> CSharpAssembly
    Isolator --> PythonModule
    CSharpAssembly --> CSharpTypes
    CSharpTypes --> CSharpInstance
    PythonModule --> PythonTypes
    PythonTypes --> PythonWrapper
    PythonWrapper --> PythonInstance
```

**Algorithm Loading and Instantiation Flow for C# and Python**

Sources: [AlgorithmFactory/Loader.cs:32-111](), [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:88-189]()

---

## Summary

The Core Algorithm Framework centers on the `QCAlgorithm` base class and provides:

1. **Unified API**: Single interface (`IAlgorithm`) for both C# and Python algorithms.
2. **Lifecycle Management**: Well-defined initialization, execution, and termination phases.
3. **Modular Design**: Framework models allow separation of concerns.
4. **Extensibility**: Multiple customization points for securities, data, events, and models.
5. **Engine Integration**: Clean integration with LEAN engine components.

For detailed information on specific subsystems:
- Algorithm lifecycle methods and properties: [QCAlgorithm Class](#2.1)
- Python-specific implementation: [Python Integration](#2.2)
- Technical analysis tools: [Indicators Framework](#2.3)
- Modular strategy composition: [Algorithm Framework](#2.4)
- Time-based events: [Event Scheduling](#2.5)
- Historical data requests: [Historical Data Access](#2.6)
- Example and template algorithms: [Example and Template Algorithms](#2.7)

Sources: [Algorithm/QCAlgorithm.cs:70-250](), [Common/Interfaces/IAlgorithm.cs:51-199](), [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:44-189](), [Engine/Setup/ISetupHandler.cs:1-29]()

---

