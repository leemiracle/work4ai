<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 3 Engine and Execution · fetched 2026-11-12 -->

# Engine and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Brokerages/DefaultConnectionHandler.cs](Brokerages/DefaultConnectionHandler.cs)
- [Brokerages/IConnectionHandler.cs](Brokerages/IConnectionHandler.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/Brokerages/BrokerageName.cs](Common/Brokerages/BrokerageName.cs)
- [Common/Brokerages/IBrokerageModel.cs](Common/Brokerages/IBrokerageModel.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Interfaces/IJobQueueHandler.cs](Common/Interfaces/IJobQueueHandler.cs)
- [Common/Isolator.cs](Common/Isolator.cs)
- [Common/IsolatorLimitResult.cs](Common/IsolatorLimitResult.cs)
- [Common/OS.cs](Common/OS.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Python/PythonInitializer.cs](Common/Python/PythonInitializer.cs)
- [Common/Util/CashAmountUtil.cs](Common/Util/CashAmountUtil.cs)
- [Common/Util/WorkerThread.cs](Common/Util/WorkerThread.cs)
- [Engine/AlgorithmManager.cs](Engine/AlgorithmManager.cs)
- [Engine/Engine.cs](Engine/Engine.cs)
- [Engine/LeanEngineAlgorithmHandlers.cs](Engine/LeanEngineAlgorithmHandlers.cs)
- [Engine/LeanEngineSystemHandlers.cs](Engine/LeanEngineSystemHandlers.cs)
- [Engine/Results/BacktestingResultHandler.cs](Engine/Results/BacktestingResultHandler.cs)
- [Engine/Results/BaseResultsHandler.cs](Engine/Results/BaseResultsHandler.cs)
- [Engine/Results/IResultHandler.cs](Engine/Results/IResultHandler.cs)
- [Engine/Results/LiveTradingResultHandler.cs](Engine/Results/LiveTradingResultHandler.cs)
- [Engine/Setup/BacktestingSetupHandler.cs](Engine/Setup/BacktestingSetupHandler.cs)
- [Engine/Setup/BaseSetupHandler.cs](Engine/Setup/BaseSetupHandler.cs)
- [Engine/Setup/BrokerageSetupHandler.cs](Engine/Setup/BrokerageSetupHandler.cs)
- [Engine/Setup/ConsoleSetupHandler.cs](Engine/Setup/ConsoleSetupHandler.cs)
- [Engine/Setup/ISetupHandler.cs](Engine/Setup/ISetupHandler.cs)
- [Launcher/Program.cs](Launcher/Program.cs)
- [Launcher/QuantConnect.Lean.Launcher.csproj](Launcher/QuantConnect.Lean.Launcher.csproj)
- [Launcher/config.json](Launcher/config.json)
- [Tests/AlgorithmFactory/LoaderTests.cs](Tests/AlgorithmFactory/LoaderTests.cs)
- [Tests/Common/AlgorithmConfigurationTests.cs](Tests/Common/AlgorithmConfigurationTests.cs)
- [Tests/Common/BrokerageNameTests.cs](Tests/Common/BrokerageNameTests.cs)
- [Tests/Common/IsolatorTests.cs](Tests/Common/IsolatorTests.cs)
- [Tests/Common/OSTests.cs](Tests/Common/OSTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)

</details>



This page provides an overview of the LEAN algorithmic trading engine architecture, covering the primary execution loop, the handler ecosystem, and initialization lifecycle. The engine orchestrates tasks, manages thread lifecycles, and coordinates between data feeds, transaction handlers, and algorithm state for both backtesting and live trading.

For details on the engine architecture and dependency injection, see [Engine Architecture](#3.1). For details on the algorithm time-step execution loop, see [Algorithm Manager](#3.2). For reporting and diagnostics, see [Result Handling](#3.3). For initialization configuration, see [Setup Handlers](#3.4). For time monitoring and event notifications, see [Real-Time Handlers and Messaging](#3.5).

## Engine Architecture

The LEAN `Engine` class coordinates execution by separating infrastructure concerns into `LeanEngineSystemHandlers` and algorithm-specific components into `LeanEngineAlgorithmHandlers`. The `Engine.Run` method performs the main initialization sequence, including setting up authentication, loading the algorithm instance via setup handlers, and launching the `AlgorithmManager`.

For details, see [Engine Architecture](#3.1).

Title: Engine Handler Ecosystem and Execution Flow
```mermaid
graph TB
    Engine["Engine"]
    
    subgraph "System Handlers"
        SystemHandlers["LeanEngineSystemHandlers"]
        NotifyHandler["IMessagingHandler"]
        ApiHandler["IApi"]
        LeanManager["ILeanManager"]
    end
    
    subgraph "Algorithm Handlers"
        AlgHandlers["LeanEngineAlgorithmHandlers"]
        Setup["ISetupHandler"]
        DataFeed["IDataFeed"]
        Results["IResultHandler"]
        Transactions["ITransactionHandler"]
        RealTime["IRealTimeHandler"]
    end
    
    subgraph "Execution Components"
        AlgManager["AlgorithmManager"]
        Algorithm["IAlgorithm"]
        Synchronizer["ISynchronizer"]
    end
    
    Engine --> SystemHandlers
    Engine --> AlgHandlers
    Engine --> AlgManager
    
    SystemHandlers --> NotifyHandler
    SystemHandlers --> ApiHandler
    SystemHandlers --> LeanManager
    
    AlgHandlers --> Setup
    AlgHandlers --> DataFeed
    AlgHandlers --> Results
    AlgHandlers --> Transactions
    AlgHandlers --> RealTime
    
    AlgManager --> Algorithm
    AlgManager --> Synchronizer
```
Sources: [Engine/Engine.cs:59-64](), [Engine/Engine.cs:72-78](), [Engine/Engine.cs:87-90](), [Launcher/Program.cs:64-69]()

## Algorithm Manager

The `AlgorithmManager` class drives the main event loop of LEAN. It processes incoming `TimeSlice` objects from the data synchronization pipeline, updates security prices, checks margin requirements, evaluates corporate actions, and fires algorithm event handlers such as `OnData`.

For details, see [Algorithm Manager](#3.2).

Title: AlgorithmManager Time-Step Execution Loop
```mermaid
graph TB
    Start["AlgorithmManager.Run"]
    TimeSlice["Get Next TimeSlice"]
    
    subgraph "Execution Pipeline"
        CheckStatus["Check Algorithm Status"]
        UpdateSec["Update Securities Data"]
        MarginCall["Process Margin Calls"]
        EventHandlers["Fire Algorithm Event Handlers"]
        ProcessOrders["Process Synchronous Orders"]
    end
    
    AlgEnd["Algorithm.OnEndOfAlgorithm"]
    
    Start --> TimeSlice
    TimeSlice --> CheckStatus
    CheckStatus --> UpdateSec
    UpdateSec --> MarginCall
    MarginCall --> EventHandlers
    
    subgraph "Event Invocation"
        OnData["OnData(slice)"]
        OnSplits["OnSplits(splits)"]
        OnDividends["OnDividends(dividends)"]
    end
    
    EventHandlers --> OnData
    EventHandlers --> OnSplits
    EventHandlers --> OnDividends
    
    OnData --> ProcessOrders
    ProcessOrders --> TimeSlice
    TimeSlice --> AlgEnd
```
Sources: [Engine/AlgorithmManager.cs:120-160](), [Engine/AlgorithmManager.cs:240-260](), [Engine/AlgorithmManager.cs:468-490]()

## Result Handling

LEAN uses the `IResultHandler` interface to process, format, and deliver performance statistics, charting series, order events, and debugging diagnostics. Implementations differ based on whether LEAN is executing a local backtest or running live trading against a brokerage.

For details, see [Result Handling](#3.3).

| Handler Class | Execution Mode | Key Responsibilities |
|---|---|---|
| `BacktestingResultHandler` | Backtest | Local file persistence, packet aggregation, performance metrics calculation |
| `LiveTradingResultHandler` | Live | Real-time streaming to cloud/UI, API integration, charting series sampling |

Sources: [Engine/Results/BacktestingResultHandler.cs:39-44](), [Engine/Results/LiveTradingResultHandler.cs:45-48](), [Engine/Results/BaseResultsHandler.cs:43-44]()

## Setup Handlers

The `ISetupHandler` interface initializes the algorithm environment before execution begins. It loads the compiled assembly via an `Isolator`, determines starting cash and dates, establishes subscription configurations, and sets up warmup requirements.

For details, see [Setup Handlers](#3.4).

- **BrokerageSetupHandler**: Connects to live brokerage accounts to retrieve initial cash, portfolio holdings, and active orders [Engine/Setup/BrokerageSetupHandler.cs:41-42]().
- **BacktestingSetupHandler**: Configures parameters, start dates, and cash balances based on backtest job packets [Engine/Setup/BacktestingSetupHandler.cs:34-35]().

Sources: [Engine/Setup/ISetupHandler.cs:24-25](), [Engine/Setup/BrokerageSetupHandler.cs:148-150](), [Engine/Setup/BacktestingSetupHandler.cs:136-140]()

## Real-Time Handlers and Messaging

Real-time handlers (`IRealTimeHandler`) monitor clock time during algorithm execution to trigger scheduled events, periodic logging, and time-based checks independently of incoming market data. Concurrently, the messaging infrastructure routes notifications, runtime errors, and debug messages through `IMessagingHandler`.

For details, see [Real-Time Handlers and Messaging](#3.5).

Sources: [Launcher/config.cs:35-36](), [Engine/Engine.cs:72-78]()

---

