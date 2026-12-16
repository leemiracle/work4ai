# Page: Introduction to LEAN

# Introduction to LEAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.travis.yml](.travis.yml)
- [.vs/readme.md](.vs/readme.md)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/launch_research.sh](.vscode/launch_research.sh)
- [.vscode/readme.md](.vscode/readme.md)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj](Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj)
- [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj](Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj)
- [Algorithm.Python/QuantConnect.Algorithm.Python.csproj](Algorithm.Python/QuantConnect.Algorithm.Python.csproj)
- [Algorithm.Python/readme.md](Algorithm.Python/readme.md)
- [Algorithm/QuantConnect.Algorithm.csproj](Algorithm/QuantConnect.Algorithm.csproj)
- [AlgorithmFactory/DebuggerHelper.cs](AlgorithmFactory/DebuggerHelper.cs)
- [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj](AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj)
- [Common/QuantConnect.csproj](Common/QuantConnect.csproj)
- [Dockerfile](Dockerfile)
- [Engine/DataFeeds/BaseDataExchange.cs](Engine/DataFeeds/BaseDataExchange.cs)
- [Engine/DataFeeds/Enumerators/EnqueueableEnumerator.cs](Engine/DataFeeds/Enumerators/EnqueueableEnumerator.cs)
- [Engine/DataFeeds/Enumerators/SubscriptionDataEnumerator.cs](Engine/DataFeeds/Enumerators/SubscriptionDataEnumerator.cs)
- [Engine/DataFeeds/SubscriptionUtils.cs](Engine/DataFeeds/SubscriptionUtils.cs)
- [Engine/DataFeeds/WorkScheduling/BaseWorkScheduler.cs](Engine/DataFeeds/WorkScheduling/BaseWorkScheduler.cs)
- [Engine/DataFeeds/WorkScheduling/WeightedWorkQueue.cs](Engine/DataFeeds/WorkScheduling/WeightedWorkQueue.cs)
- [Engine/DataFeeds/WorkScheduling/WeightedWorkScheduler.cs](Engine/DataFeeds/WorkScheduling/WeightedWorkScheduler.cs)
- [Engine/DataFeeds/WorkScheduling/WorkItem.cs](Engine/DataFeeds/WorkScheduling/WorkItem.cs)
- [Engine/QuantConnect.Lean.Engine.csproj](Engine/QuantConnect.Lean.Engine.csproj)
- [Indicators/QuantConnect.Indicators.csproj](Indicators/QuantConnect.Indicators.csproj)
- [QuantConnect.Lean.sln](QuantConnect.Lean.sln)
- [Report/QuantConnect.Report.csproj](Report/QuantConnect.Report.csproj)
- [Research/BasicCSharpQuantBookTemplate.ipynb](Research/BasicCSharpQuantBookTemplate.ipynb)
- [Research/BasicQuantBookTemplate.ipynb](Research/BasicQuantBookTemplate.ipynb)
- [Research/Initialize.csx](Research/Initialize.csx)
- [Research/KitchenSinkCSharpQuantBookTemplate.ipynb](Research/KitchenSinkCSharpQuantBookTemplate.ipynb)
- [Research/KitchenSinkQuantBookTemplate.ipynb](Research/KitchenSinkQuantBookTemplate.ipynb)
- [Research/QuantConnect.Research.csproj](Research/QuantConnect.Research.csproj)
- [Research/readme.md](Research/readme.md)
- [Tests/Engine/DataFeeds/BaseDataExchangeTests.cs](Tests/Engine/DataFeeds/BaseDataExchangeTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/EnqueableEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/EnqueableEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/SubscriptionDataEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/SubscriptionDataEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/SubscriptionUtilsTests.cs](Tests/Engine/DataFeeds/SubscriptionUtilsTests.cs)
- [Tests/QuantConnect.Tests.csproj](Tests/QuantConnect.Tests.csproj)
- [ci_build_stubs.sh](ci_build_stubs.sh)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This document provides a high-level overview of the LEAN Algorithmic Trading Engine, covering its core architecture, major system components, execution modes (backtesting and live trading), and language integrations. It is intended for software engineers and quantitative developers seeking a technical understanding of LEAN's codebase organization and subsystem interactions.

Sources: [readme.md:1-25](), [Common/QuantConnect.csproj:1-15]()

---

## What is LEAN?
LEAN is an institutional-grade, event-driven algorithmic trading engine designed for quantitative research, backtesting, and live execution. Built primarily in C# (.NET 10.0) with robust Python interoperability via Python.NET, LEAN offers a modular architecture where every subsystem is pluggable and replaceable through defined interfaces.

### Core Architectural Principles
- **Event-Driven Engine**: Processes market data ticks, bars, and custom data via an asynchronous or synchronous subscription stream managed by `AlgorithmManager` and `SubscriptionSynchronizer`.
- **Unified Backtesting and Live Trading**: Employs identical algorithm logic and API wrappers across historical simulation and real-time live trading brokerages.
- **Modular Dependency Injection**: Uses component containers (`LeanEngineSystemHandlers`, `LeanEngineAlgorithmHandlers`) and composition patterns to wire up database handlers, data feeds, and transaction managers.

Sources: [readme.md:22-50](), [Common/QuantConnect.csproj:1-10](), [Engine/QuantConnect.Lean.Engine.csproj:1-26]()

---

## Core Capabilities and Asset Classes
LEAN supports multi-asset algorithmic trading out of the box, handling equities, options, futures, forex, crypto, and CFDs across multiple data resolutions (tick, second, minute, hour, daily).

| Capability | Component / Project | Implementation Details |
|------------|---|---|
| **Asset Classes** | `QuantConnect.Common` | Asset models for Equity, Option, Future, Forex, Crypto, Index, and CFD [Common/QuantConnect.csproj:5-15]() |
| **Technical Indicators** | `QuantConnect.Indicators` | Over 200 technical indicators, candlestick patterns, and option pricing models [Indicators/QuantConnect.Indicators.csproj:1-15]() |
| **Algorithm Framework** | `QuantConnect.Algorithm.Framework` | Modular Alpha, Portfolio Construction, Execution, Risk Management, and Universe Selection models [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj:1-16]() |
| **Research Environment** | `QuantConnect.Research` | Jupyter notebooks and `QuantBook` API integration for interactive analysis [Research/QuantConnect.Research.csproj:1-14]() |
| **Reporting & Diagnostics** | `QuantConnect.Report` | Trade analysis, drawdown calculations, and HTML performance report generation [Report/QuantConnect.Report.csproj:1-15]() |

Sources: [Common/QuantConnect.csproj:1-15](), [Indicators/QuantConnect.Indicators.csproj:1-15](), [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj:1-16](), [Research/QuantConnect.Research.csproj:1-14](), [Report/QuantConnect.Report.csproj:1-15]()

---

## System Architecture Overview (Code Entity Mapping)
The following diagram bridges the natural language concepts of LEAN's architecture to the underlying C# classes and project namespaces (`QuantConnect.Lean.Engine`, `QuantConnect.Algorithm`, `QuantConnect.Common`).

Title: LEAN System Component to Code Entity Mapping
```mermaid
graph TB
    subgraph "LauncherNamespace"
        Program["Program.cs<br/>Main()"]
    end

    subgraph "EngineNamespace"
        EngineClass["Engine.cs<br/>Engine.Run()"]
        AlgoMgr["AlgorithmManager.cs<br/>AlgorithmManager.Run()"]
        SysHandlers["LeanEngineSystemHandlers.cs"]
        AlgoHandlers["LeanEngineAlgorithmHandlers.cs"]
    end

    subgraph "AlgorithmNamespace"
        IAlgo["IAlgorithm<br/>(interface)"]
        BaseAlgo["QCAlgorithm.cs<br/>(base class)"]
    end

    subgraph "CommonNamespace"
        Config["QuantConnect.Configuration<br/>Config.cs"]
        Logging["QuantConnect.Logging<br/>Log.cs"]
    end

    Program -->|Initializes| SysHandlers
    Program -->|Initializes| AlgoHandlers
    Program -->|Starts| EngineClass
    EngineClass -->|Orchestrates| AlgoMgr
    AlgoMgr -->|Executes| IAlgo
    IAlgo -->|Inherits| BaseAlgo
    EngineClass -->|Uses| Config
    EngineClass -->|Uses| Logging
```
Sources: [Common/QuantConnect.csproj:1-15](), [Engine/QuantConnect.Lean.Engine.csproj:1-26](), [Algorithm/QuantConnect.Algorithm.csproj:1-16]()

---

## Execution Flow and Data Pipeline
LEAN orchestrates algorithm execution through a multi-threaded engine loop that coordinates data feeds, brokerage order execution, and algorithm time steps.

Title: LEAN Execution and Data Flow Sequence
```mermaid
sequenceDiagram
    participant User as "User/CLI"
    participant Launcher as "Program.cs"
    participant Engine as "Engine.cs"
    participant AlgoMgr as "AlgorithmManager.cs"
    participant Algo as "QCAlgorithm"
    participant Feed as "IDataFeed"

    User->>Launcher: "Execute start command"
    Launcher->>Engine: "Engine.Run(job, algorithmManager)"
    Engine->>AlgoMgr: "Initialize algorithm instance"
    AlgoMgr->>Algo: "Initialize()"
    
    loop "Time-Step / Event Loop"
        Feed->>AlgoMgr: "Provide Slice data packet"
        AlgoMgr->>Algo: "OnData(slice)"
        Algo->>AlgoMgr: "Submit orders / Update portfolio"
    end
    
    AlgoMgr->>Algo: "OnEndOfAlgorithm()"
```
Sources: [Engine/QuantConnect.Lean.Engine.csproj:1-26](), [Algorithm/QuantConnect.Algorithm.csproj:1-16]()

---

## Language Integration: C# and Python
LEAN supports algorithm development in both C# and Python:
- **C# Algorithms**: Compiled into assemblies (e.g., `QuantConnect.Algorithm.CSharp.dll`) and dynamically loaded via reflection in `QuantConnect.AlgorithmFactory` [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj:1-14](), [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj:1-15]().
- **Python Algorithms**: Executed within the same process via `QuantConnect.pythonnet`, mapping Python algorithm scripts directly to .NET base classes using wrapper classes like `AlgorithmPythonWrapper` [Algorithm.Python/QuantConnect.Algorithm.Python.csproj:1-14](), [Common/QuantConnect.csproj:38]().

Sources: [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj:1-14](), [Algorithm.Python/QuantConnect.Algorithm.Python.csproj:1-14](), [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj:1-15](), [Common/QuantConnect.csproj:38]()

---

## Quality Assurance and Testing Infrastructure
Reliability is enforced through a rigorous testing framework encompassing unit tests, regression tests, and automated CI pipelines:
- **Unit Tests**: Over 12,000 unit tests housed in `QuantConnect.Tests.csproj` validating individual indicators, data structures, and brokerages [Tests/QuantConnect.Tests.csproj:1-16]().
- **Regression Tests**: Automated verification suites checking historical algorithm output against deterministic golden datasets [readme.md:9]().

Sources: [Tests/QuantConnect.Tests.csproj:1-16](), [readme.md:9]()

---

# Page: Core Algorithm Framework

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

# Page: QCAlgorithm Class

# QCAlgorithm Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/IsMarketOpenCheckAlgorithm.cs](Algorithm.CSharp/IsMarketOpenCheckAlgorithm.cs)
- [Algorithm.CSharp/IsMarketOpenCheckWithExtendedMarketHoursAlgorithm.cs](Algorithm.CSharp/IsMarketOpenCheckWithExtendedMarketHoursAlgorithm.cs)
- [Algorithm.CSharp/OptionOrdersOnSplitRegressionAlgorithm.cs](Algorithm.CSharp/OptionOrdersOnSplitRegressionAlgorithm.cs)
- [Algorithm.CSharp/StatisticsResultsAlgorithm.cs](Algorithm.CSharp/StatisticsResultsAlgorithm.cs)
- [Algorithm.Python/StatisticsResultsAlgorithm.py](Algorithm.Python/StatisticsResultsAlgorithm.py)
- [Algorithm/QCAlgorithm.Plotting.cs](Algorithm/QCAlgorithm.Plotting.cs)
- [Algorithm/QCAlgorithm.Trading.cs](Algorithm/QCAlgorithm.Trading.cs)
- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Common/Algorithm/Framework/Portfolio/PortfolioTarget.cs](Common/Algorithm/Framework/Portfolio/PortfolioTarget.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/AlgorithmSettings.cs](Common/AlgorithmSettings.cs)
- [Common/Api/BaseOptimization.cs](Common/Api/BaseOptimization.cs)
- [Common/Api/Optimization.cs](Common/Api/Optimization.cs)
- [Common/Api/OptimizationBacktest.cs](Common/Api/OptimizationBacktest.cs)
- [Common/Api/OptimizationBacktestJsonConverter.cs](Common/Api/OptimizationBacktestJsonConverter.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Interfaces/IAlgorithmSettings.cs](Common/Interfaces/IAlgorithmSettings.cs)
- [Common/Optimizer/Objectives/Constraint.cs](Common/Optimizer/Objectives/Constraint.cs)
- [Common/Optimizer/Objectives/Objective.cs](Common/Optimizer/Objectives/Objective.cs)
- [Common/Optimizer/Objectives/Target.cs](Common/Optimizer/Objectives/Target.cs)
- [Common/Optimizer/Parameters/OptimizationParameter.cs](Common/Optimizer/Parameters/OptimizationParameter.cs)
- [Common/Optimizer/Parameters/OptimizationStepParameter.cs](Common/Optimizer/Parameters/OptimizationStepParameter.cs)
- [Common/Orders/Fees/GDAXFeeModel.cs](Common/Orders/Fees/GDAXFeeModel.cs)
- [Common/Orders/OrderResponse.cs](Common/Orders/OrderResponse.cs)
- [Common/Orders/OrderResponseErrorCode.cs](Common/Orders/OrderResponseErrorCode.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Python/BuyingPowerModelPythonWrapper.cs](Common/Python/BuyingPowerModelPythonWrapper.cs)
- [Common/Securities/BuyingPowerModel.cs](Common/Securities/BuyingPowerModel.cs)
- [Common/Securities/BuyingPowerModelExtensions.cs](Common/Securities/BuyingPowerModelExtensions.cs)
- [Common/Securities/CashBuyingPowerModel.cs](Common/Securities/CashBuyingPowerModel.cs)
- [Common/Securities/IBuyingPowerModel.cs](Common/Securities/IBuyingPowerModel.cs)
- [Common/Securities/SecurityMarginModel.cs](Common/Securities/SecurityMarginModel.cs)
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
- [Optimizer/OptimizationNodePacket.cs](Optimizer/OptimizationNodePacket.cs)
- [Optimizer/Strategies/OptimizationStrategySettings.cs](Optimizer/Strategies/OptimizationStrategySettings.cs)
- [Tests/Algorithm/AlgorithmPlottingTests.cs](Tests/Algorithm/AlgorithmPlottingTests.cs)
- [Tests/Algorithm/AlgorithmSettingsTest.cs](Tests/Algorithm/AlgorithmSettingsTest.cs)
- [Tests/Algorithm/AlgorithmTradingTests.cs](Tests/Algorithm/AlgorithmTradingTests.cs)
- [Tests/Algorithm/CashModelAlgorithmTradingTests.cs](Tests/Algorithm/CashModelAlgorithmTradingTests.cs)
- [Tests/Algorithm/Framework/Portfolio/PortfolioTargetTests.cs](Tests/Algorithm/Framework/Portfolio/PortfolioTargetTests.cs)
- [Tests/Api/OptimizationBacktestJsonConverterTests.cs](Tests/Api/OptimizationBacktestJsonConverterTests.cs)
- [Tests/Api/OptimizationTests.cs](Tests/Api/OptimizationTests.cs)
- [Tests/Common/AlgorithmConfigurationTests.cs](Tests/Common/AlgorithmConfigurationTests.cs)
- [Tests/Common/Securities/BuyingPowerModelTests.cs](Tests/Common/Securities/BuyingPowerModelTests.cs)
- [Tests/Common/Securities/CashBuyingPowerModelTests.cs](Tests/Common/Securities/CashBuyingPowerModelTests.cs)
- [Tests/Common/Securities/SecurityMarginModelTests.cs](Tests/Common/Securities/SecurityMarginModelTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)
- [Tests/Optimizer/Objectives/ConstraintTests.cs](Tests/Optimizer/Objectives/ConstraintTests.cs)
- [Tests/Optimizer/Objectives/TargetTests.cs](Tests/Optimizer/Objectives/TargetTests.cs)
- [Tests/Optimizer/OptimizationNodePacketTests.cs](Tests/Optimizer/OptimizationNodePacketTests.cs)
- [Tests/Python/SecurityCustomModelTests.cs](Tests/Python/SecurityCustomModelTests.cs)

</details>



## Purpose and Scope

The `QCAlgorithm` class is the base class for all user algorithms in LEAN. It provides the core API surface that algorithm developers interact with, managing portfolio state, securities, transactions, data subscriptions, and algorithm lifecycle. Both C# and Python algorithms inherit from or wrap this class.

For information about the Algorithm Framework (modular alpha/portfolio/execution models), see [Algorithm Framework](#2.4). For Python-specific integration details, see [Python Integration](#2.2). For indicator usage, see [Indicators Framework](#2.3).

**Sources:** [Algorithm/QCAlgorithm.cs:65-70]()

---

## Class Architecture Overview

The `QCAlgorithm` class is implemented as a partial class across multiple files, each handling a distinct functional area:

| File | Purpose |
|------|---------|
| `Algorithm/QCAlgorithm.cs` | Core class definition, properties, lifecycle methods |
| `Algorithm/QCAlgorithm.Trading.cs` | Order placement methods (`Buy`, `Sell`, `MarketOrder`, etc.) |
| `Algorithm/QCAlgorithm.History.cs` | Historical data access (`History` methods, warmup) |
| `Algorithm/QCAlgorithm.Indicators.cs` | Technical indicator creation and registration |
| `Algorithm/QCAlgorithm.Universe.cs` | Universe selection and dynamic security management |
| `Algorithm/QCAlgorithm.Python.cs` | Python-specific method overloads and Pandas integration |
| `Algorithm/QCAlgorithm.Framework.cs` | Algorithm Framework model integration |

```mermaid
graph TB
    subgraph "Code Entity Space"
        IAlgorithm["IAlgorithm Interface<br/>QuantConnect.Interfaces.IAlgorithm"]
        QCAlgorithm["QCAlgorithm Base Class<br/>QuantConnect.Algorithm.QCAlgorithm"]
        QCAlgoCore["QCAlgorithm.cs"]
        QCAlgoTrading["QCAlgorithm.Trading.cs"]
        QCAlgoHistory["QCAlgorithm.History.cs"]
        QCAlgoIndicators["QCAlgorithm.Indicators.cs"]
        QCAlgoUniverse["QCAlgorithm.Universe.cs"]
        QCAlgoPython["QCAlgorithm.Python.cs"]
        
        UserCSharp["User C# Algorithm<br/>MyAlgorithm : QCAlgorithm"]
        UserPython["User Python Algorithm<br/>class MyAlgorithm(QCAlgorithm)"]
        AlgoPyWrapper["AlgorithmPythonWrapper<br/>QuantConnect.AlgorithmFactory.Python.Wrappers.AlgorithmPythonWrapper"]
    end

    IAlgorithm --> QCAlgorithm
    QCAlgorithm --> QCAlgoCore
    QCAlgorithm --> QCAlgoTrading
    QCAlgorithm --> QCAlgoHistory
    QCAlgorithm --> QCAlgoIndicators
    QCAlgorithm --> QCAlgoUniverse
    QCAlgorithm --> QCAlgoPython
    
    UserCSharp -.inherits.-> QCAlgorithm
    UserPython -.inherits.-> QCAlgorithm
    AlgoPyWrapper -.wraps.-> UserPython
    AlgoPyWrapper -.implements.-> IAlgorithm
```

**Diagram: QCAlgorithm Partial Class Structure and Inheritance**

**Sources:** [Algorithm/QCAlgorithm.cs:70](), [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:50-54](), [Common/Interfaces/IAlgorithm.cs:49-53]()

---

## Algorithm Lifecycle

The LEAN engine orchestrates algorithm execution through a well-defined lifecycle of method calls managed primarily by `AlgorithmManager` and `ISetupHandler` implementations.

```mermaid
sequenceDiagram
    participant Engine as "QuantConnect.Lean.Engine.Engine"
    participant SetupHandler as "QuantConnect.Lean.Engine.Setup.BacktestingSetupHandler"
    participant AlgorithmManager as "QuantConnect.Lean.Engine.AlgorithmManager"
    participant QCAlgorithm as "QuantConnect.Algorithm.QCAlgorithm"
    
    Engine->>SetupHandler: CreateAlgorithmInstance()
    SetupHandler->>QCAlgorithm: new QCAlgorithm()
    Note over QCAlgorithm: Constructor initializes<br/>Securities, Portfolio,<br/>Transactions, etc.
    
    Engine->>SetupHandler: Setup()
    SetupHandler->>QCAlgorithm: Initialize()
    Note over QCAlgorithm: User implements this<br/>to configure algorithm
    
    SetupHandler->>QCAlgorithm: PostInitialize()
    Note over QCAlgorithm: Validates configuration,<br/>sets up framework models,<br/>determines warmup period
    
    opt Warmup Period
        SetupHandler->>QCAlgorithm: SetDateTime(warmupStartTime)
        AlgorithmManager->>QCAlgorithm: IsWarmingUp = true
        loop Warmup Data
            AlgorithmManager->>QCAlgorithm: Update securities & indicators
            AlgorithmManager->>QCAlgorithm: OnData(Slice)
        end
        AlgorithmManager->>QCAlgorithm: SetFinishedWarmingUp()
        AlgorithmManager->>QCAlgorithm: IsWarmingUp = false
    end
    
    loop Each TimeSlice
        AlgorithmManager->>QCAlgorithm: SetDateTime(time)
        AlgorithmManager->>QCAlgorithm: SetCurrentSlice(slice)
        
        opt Security Changes
            AlgorithmManager->>QCAlgorithm: OnSecuritiesChanged(changes)
        end
        
        opt Corporate Actions
            AlgorithmManager->>QCAlgorithm: OnSplits(splits)
            AlgorithmManager->>QCAlgorithm: OnDividends(dividends)
            AlgorithmManager->>QCAlgorithm: OnDelistings(delistings)
        end
        
        AlgorithmManager->>QCAlgorithm: OnData(slice)
        
        opt Order Events
            AlgorithmManager->>QCAlgorithm: OnOrderEvent(orderEvent)
        end
    end
    
    AlgorithmManager->>QCAlgorithm: OnEndOfAlgorithm()
```

**Diagram: Algorithm Lifecycle Method Call Sequence**

### Lifecycle Methods

| Method | Call Timing | Purpose |
|--------|-------------|---------|
| **Constructor** | Once at creation | Initializes core components (`Securities`, `Portfolio`, `Transactions`, etc.) |
| `Initialize()` | Once after construction | User implements to configure securities, indicators, schedules, etc. |
| `OnWarmupFinished()` | Once after warmup (optional) | Signals transition from warmup to live data |
| `OnData(Slice)` | Every time slice | Primary data handler for new market data |
| `OnSecuritiesChanged(SecurityChanges)` | When universe changes | Notifies additions/removals from active securities |
| `OnOrderEvent(OrderEvent)` | On order state changes | Handles order fills, cancellations, errors |
| `OnEndOfAlgorithm()` | Once at completion | Cleanup and final calculations |

**Sources:** [Engine/AlgorithmManager.cs:120-124](), [Algorithm/QCAlgorithm.cs:169-172](), [Engine/AlgorithmManager.cs:144-160]()

---

## Core Properties and Components

The `QCAlgorithm` class exposes core components as properties, providing centralized access to system functionality:

### Primary Components

| Property | Type | Purpose |
|----------|------|---------|
| `Securities` | `SecurityManager` | Collection of all securities (stocks, options, futures, etc.) |
| `Portfolio` | `SecurityPortfolioManager` | Portfolio holdings, cash, and P&L tracking |
| `Transactions` | `SecurityTransactionManager` | Order submission and transaction management |
| `SubscriptionManager` | `SubscriptionManager` | Data subscription configuration and management |
| `UniverseManager` | `UniverseManager` | Universe selection and dynamic security management |
| `Schedule` | `ScheduleManager` | Event scheduling with `DateRules` and `TimeRules` |
| `Notify` | `NotificationManager` | Email, SMS, and webhook notifications |

**Sources:** [Common/Interfaces/IAlgorithm.cs:71-121](), [Algorithm/QCAlgorithm.Trading.cs:42]()

### Time and State Properties

| Property | Type | Purpose |
|----------|------|---------|
| `Time` | `DateTime` | Current algorithm time in the algorithm's TimeZone |
| `UtcTime` | `DateTime` | Current algorithm time in UTC |
| `IsWarmingUp` | `bool` | True during warmup period |
| `Status` | `AlgorithmStatus` | Current execution status (`Running`, `Deleted`, etc.) |

**Sources:** [Common/Interfaces/IAlgorithm.cs:184-230]()

### Initialization in Constructor

The `QCAlgorithm` constructor initializes the fundamental building blocks required for any strategy. It sets up the `TimeKeeper`, `SecurityManager`, `SecurityPortfolioManager`, and loads the `MarketHoursDatabase` and `SymbolPropertiesDatabase`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Constructor["QCAlgorithm Constructor<br/>QuantConnect.Algorithm.QCAlgorithm"]
        TimeKeeper["Initialize TimeKeeper<br/>_timeKeeper"]
        SubManager["Initialize SubscriptionManager<br/>SubscriptionManager"]
        SecManager["Initialize SecurityManager<br/>SecurityManager"]
        TransManager["Initialize SecurityTransactionManager<br/>SecurityTransactionManager"]
        PortManager["Initialize SecurityPortfolioManager<br/>SecurityPortfolioManager"]
        MarketHours["Load MarketHoursDatabase<br/>MarketHoursDatabase"]
        SymProps["Load SymbolPropertiesDatabase<br/>SymbolPropertiesDatabase"]
        UnivManager["Initialize UniverseManager<br/>UniverseManager"]
        Scheduler["Initialize ScheduleManager<br/>ScheduleManager"]
    end

    Constructor --> TimeKeeper
    Constructor --> SubManager
    Constructor --> SecManager
    Constructor --> TransManager
    Constructor --> PortManager
    Constructor --> MarketHours
    Constructor --> SymProps
    Constructor --> UnivManager
    Constructor --> Scheduler
```

**Diagram: QCAlgorithm Constructor Initialization Sequence**

**Sources:** [Algorithm/QCAlgorithm.cs:135-140]()

---

## Integration with LEAN Engine

The `QCAlgorithm` class serves as the central interface between user code and the LEAN engine. The engine interacts with algorithms through the `IAlgorithm` interface.

### Key Interaction Points

1. **Initialization**: `ISetupHandler` implementations (such as `BrokerageSetupHandler` or `BacktestingSetupHandler`) create the algorithm instance and invoke `Initialize()`.
2. **Time Progression**: `AlgorithmManager` updates time and slices each time step.
3. **Data Delivery**: `AlgorithmManager` invokes `OnData(Slice)` with new market data.
4. **Order Processing**: Algorithms submit orders via `Transactions`, which are handled by `ITransactionHandler`.
5. **Result Handling**: `IResultHandler` implementations (such as `LiveTradingResultHandler` or `BacktestingResultHandler`) sample algorithm state periodically for charting and statistics.

**Sources:** [Engine/Engine.cs:119-140](), [Engine/AlgorithmManager.cs:120-160](), [Engine/Results/LiveTradingResultHandler.cs:156-165]()

---

## Python Integration

Python algorithms are integrated through the `AlgorithmPythonWrapper` class, which implements `IAlgorithm` and delegates to a Python instance inheriting from `QCAlgorithm`.

### AlgorithmPythonWrapper Key Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| **Algorithm Creation** | Imports the Python module and finds classes inheriting from `QCAlgorithm`. |
| **C# Interface Adaptation** | Implements `IAlgorithm` and delegates calls to the underlying Python instance. |
| **Pandas Integration** | Sets up the `PandasConverter` for dataframe conversions. |
| **Method Caching** | Caches references to Python methods (`_onData`, `_onEndOfDay`, etc.) to minimize C#-to-Python interop overhead. |

```mermaid
graph LR
    subgraph "Code Entity Space"
        Engine["AlgorithmManager<br/>QuantConnect.Lean.Engine.AlgorithmManager"]
        Wrapper["AlgorithmPythonWrapper<br/>QuantConnect.AlgorithmFactory.Python.Wrappers.AlgorithmPythonWrapper"]
        PyInstance["Python Algorithm Instance"]
        BaseAlgo["_baseAlgorithm<br/>QuantConnect.Algorithm.QCAlgorithm"]
    end

    Engine -->|"OnData(slice)"| Wrapper
    Wrapper -->|"Invoke Python Method"| PyInstance
    
    Engine -->|"Access Portfolio"| Wrapper
    Wrapper -->|"Direct C# Access"| BaseAlgo
```

**Diagram: Python Wrapper Dual-Mode Call Paths**

**Sources:** [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:50-54](), [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:120-130]()

---

## Event Handler Methods

The algorithm lifecycle includes numerous event handlers that users can override to respond to specific conditions.

### Primary Event Handlers

| Method | Signature | Call Trigger |
|--------|-----------|--------------|
| `Initialize()` | `void Initialize()` | Start of the algorithm |
| `OnData(Slice)` | `void OnData(Slice slice)` | Every new data point |
| `OnOrderEvent()` | `void OnOrderEvent(OrderEvent)` | Order status changes (fills, cancels) |
| `OnEndOfAlgorithm()` | `void OnEndOfAlgorithm()` | End of backtest or live stop |

### Corporate Action Events

| Method | Call Trigger |
|--------|--------------|
| `OnSplits()` | Stock splits occur |
| `OnDividends()` | Dividends paid |
| `OnDelistings()` | Securities delisted |

**Sources:** [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:52-71](), [Engine/AlgorithmManager.cs:137-140]()

---

## Time and Warmup Management

### Warmup Period

Warmup provides historical data to initialize indicators before the algorithm starts trading. It is configured using `SetWarmup`.

```mermaid
sequenceDiagram
    participant User as "User Algorithm"
    participant QCAlgorithm as "QuantConnect.Algorithm.QCAlgorithm"
    participant AlgorithmManager as "QuantConnect.Lean.Engine.AlgorithmManager"
    
    User->>QCAlgorithm: SetWarmup(TimeSpan)
    Note over QCAlgorithm: Stores _warmupTimeSpan
    
    AlgorithmManager->>QCAlgorithm: IsWarmingUp = true
    
    loop Warmup Data
        AlgorithmManager->>QCAlgorithm: OnData(slice)
        Note over QCAlgorithm: Indicators update,<br/>but no trading
    end
    
    AlgorithmManager->>QCAlgorithm: SetFinishedWarmingUp()
    Note over QCAlgorithm: IsWarmingUp = false
```

**Diagram: Warmup Period Execution Flow**

**Sources:** [Engine/AlgorithmManager.cs:120-160]()

---

## Security and Data Management

### Adding Securities

The algorithm provides methods to add securities. Each method returns a `Security` object and registers the symbol for data subscriptions.

| Method Pattern | Purpose |
|----------------|---------|
| `AddEquity(ticker)` | Add Stock/Equity |
| `AddOption(ticker)` | Add Equity Option |
| `AddFuture(ticker)` | Add Future Contract |
| `AddCrypto(ticker)` | Add Cryptocurrency |
| `AddData<T>(ticker)` | Add Custom Data Type |

**Sources:** [Algorithm/QCAlgorithm.Trading.cs]()

### Securities Collection

The `Securities` property (`SecurityManager`) is the central repository for all security objects, providing access to market price, exchange hours, and security-specific models.

```mermaid
graph TB
    subgraph "Code Entity Space"
        QCAlgorithm["QCAlgorithm<br/>QuantConnect.Algorithm.QCAlgorithm"]
        Securities["Securities<br/>QuantConnect.Securities.SecurityManager"]
        Security["Security object<br/>QuantConnect.Securities.Security"]
        Holdings["SecurityHolding<br/>QuantConnect.Securities.SecurityHolding"]
        Exchange["SecurityExchange<br/>QuantConnect.Securities.SecurityExchange"]
    end

    QCAlgorithm --> Securities
    Securities -->|"manages"| Security
    Security --> Holdings
    Security --> Exchange
```

**Diagram: Security Management Object Graph**

**Sources:** [Common/Interfaces/IAlgorithm.cs:90-93]()

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/MarketHourAwareIntradayConsolidationRegressionAlgorithm.cs](Algorithm.CSharp/MarketHourAwareIntradayConsolidationRegressionAlgorithm.cs)
- [Algorithm.CSharp/SecuritySessionWithFutureContractRegressionAlgorithm.cs](Algorithm.CSharp/SecuritySessionWithFutureContractRegressionAlgorithm.cs)
- [Algorithm.CSharp/SecuritySessionWithOptionRegressionAlgorithm.cs](Algorithm.CSharp/SecuritySessionWithOptionRegressionAlgorithm.cs)
- [Algorithm.Python/MarketHourAwareIntradayConsolidationRegressionAlgorithm.py](Algorithm.Python/MarketHourAwareIntradayConsolidationRegressionAlgorithm.py)
- [Algorithm.Python/PandasDataFrameHistoryAlgorithm.py](Algorithm.Python/PandasDataFrameHistoryAlgorithm.py)
- [Common/AlgorithmImports.py](Common/AlgorithmImports.py)
- [Common/Data/Consolidators/BaseTimelessConsolidator.cs](Common/Data/Consolidators/BaseTimelessConsolidator.cs)
- [Common/Data/Consolidators/ConsolidatorBase.cs](Common/Data/Consolidators/ConsolidatorBase.cs)
- [Common/Data/Consolidators/DataConsolidator.cs](Common/Data/Consolidators/DataConsolidator.cs)
- [Common/Data/Consolidators/MarketHourAwareConsolidator.cs](Common/Data/Consolidators/MarketHourAwareConsolidator.cs)
- [Common/Data/Consolidators/RenkoConsolidator.cs](Common/Data/Consolidators/RenkoConsolidator.cs)
- [Common/Data/Consolidators/SequentialConsolidator.cs](Common/Data/Consolidators/SequentialConsolidator.cs)
- [Common/Data/Market/FuturesContract.cs](Common/Data/Market/FuturesContract.cs)
- [Common/Data/Market/RenkoBar.cs](Common/Data/Market/RenkoBar.cs)
- [Common/Exceptions/ClrBubbledExceptionInterpreter.cs](Common/Exceptions/ClrBubbledExceptionInterpreter.cs)
- [Common/Exceptions/SystemExceptionInterpreter.cs](Common/Exceptions/SystemExceptionInterpreter.cs)
- [Common/Python/DataConsolidatorPythonWrapper.cs](Common/Python/DataConsolidatorPythonWrapper.cs)
- [Common/Python/PandasConverter.cs](Common/Python/PandasConverter.cs)
- [Common/Python/PandasData.cs](Common/Python/PandasData.cs)
- [Common/Util/PythonUtil.cs](Common/Util/PythonUtil.cs)
- [Engine/DataFeeds/AggregationManager.cs](Engine/DataFeeds/AggregationManager.cs)
- [Indicators/ZigZag.cs](Indicators/ZigZag.cs)
- [Tests/Common/Data/BaseConsolidatorTests.cs](Tests/Common/Data/BaseConsolidatorTests.cs)
- [Tests/Common/Data/ConsolidatorBaseTests.cs](Tests/Common/Data/ConsolidatorBaseTests.cs)
- [Tests/Common/Data/Market/FuturesContractTests.cs](Tests/Common/Data/Market/FuturesContractTests.cs)
- [Tests/Common/Data/Market/OptionContractTests.cs](Tests/Common/Data/Market/OptionContractTests.cs)
- [Tests/Common/Data/MarketHourAwareConsolidatorTests.cs](Tests/Common/Data/MarketHourAwareConsolidatorTests.cs)
- [Tests/Common/Data/OpenInterestConsolidatorTests.cs](Tests/Common/Data/OpenInterestConsolidatorTests.cs)
- [Tests/Common/Data/RenkoConsolidatorTests.cs](Tests/Common/Data/RenkoConsolidatorTests.cs)
- [Tests/Common/Data/SequentialConsolidatorTests.cs](Tests/Common/Data/SequentialConsolidatorTests.cs)
- [Tests/Common/Exceptions/SystemExceptionInterpreterTests.cs](Tests/Common/Exceptions/SystemExceptionInterpreterTests.cs)
- [Tests/Common/Util/PythonUtilTests.cs](Tests/Common/Util/PythonUtilTests.cs)
- [Tests/Indicators/ZigZagTests.cs](Tests/Indicators/ZigZagTests.cs)
- [Tests/Python/AlgorithmImportsTests.cs](Tests/Python/AlgorithmImportsTests.cs)
- [Tests/Python/DataConsolidatorPythonWrapperTests.cs](Tests/Python/DataConsolidatorPythonWrapperTests.cs)
- [Tests/Python/PandasConverterTests.BackwardsCompatibility.cs](Tests/Python/PandasConverterTests.BackwardsCompatibility.cs)
- [Tests/Python/PandasConverterTests.cs](Tests/Python/PandasConverterTests.cs)
- [Tests/TestData/spy_zigzag.csv](Tests/TestData/spy_zigzag.csv)

</details>



## Purpose and Scope

This document explains LEAN's Python integration architecture, which enables users to write algorithmic trading strategies in Python while leveraging the high-performance C# engine. The integration uses Python.NET (`pythonnet`) to provide seamless interoperability between Python algorithm code and the C# LEAN engine core.

This page covers the technical implementation of Python support, including the Python.NET bridge, `AlgorithmImports.py`, `AlgorithmPythonWrapper`, `PandasConverter`, `PythonUtil` helpers, environment setup, and C#-Python interoperability.

---

## Architecture Overview

Python integration in LEAN is a first-class feature that allows Python algorithms to run within the C# LEAN engine. The architecture uses Python.NET as a bridge between managed (.NET) and unmanaged (Python) code.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Python Space"
        PyAlgo["Python Algorithm\n(inherits QCAlgorithm)"]
        AlgoImports["AlgorithmImports.py\nfrom AlgorithmImports import *"]
        PythonRuntime["Python 3.11 Runtime\nCPython"]
    end
    
    subgraph "Python.NET Bridge"
        PythonNet["pythonnet / clr\nCLR Interop Layer"]
        GIL["GIL Management\nPy.GIL()"]
    end
    
    subgraph "C# LEAN Engine"
        AlgoWrapper["AlgorithmPythonWrapper\nIAlgorithm Implementation"]
        BaseAlgorithm["QCAlgorithm Base Class\nC# Implementation"]
        Loader["Loader\nAlgorithm Discovery"]
    end
    
    PyAlgo --> AlgoImports
    AlgoImports --> PythonNet
    PythonNet --> AlgoWrapper
    AlgoWrapper --> BaseAlgorithm
    
    Loader --> PythonNet
    Loader --> AlgoWrapper
    
    GIL -.manages.-> PythonRuntime
    
    style PythonNet fill:#f9f9f9
    style AlgoWrapper fill:#f9f9f9
```

**Key Design Principles:**
- The C# engine executes all performance-critical operations and event loops.
- Python code runs for user algorithm logic (`Initialize`, `OnData`, etc.) via `AlgorithmPythonWrapper`.
- The `AlgorithmPythonWrapper` implements `IAlgorithm` to expose Python algorithms to the C# engine.
- The Global Interpreter Lock (GIL) is managed explicitly using `Py.GIL()` to ensure thread safety during cross-language calls [Common/Python/PandasData.cs:96-116](), [Common/Python/PandasConverter.cs:40-47]().

Sources: [Common/Python/PandasData.cs:96-116](), [Common/Python/PandasConverter.cs:38-47]()

---

## AlgorithmImports.py

The `AlgorithmImports.py` file serves as the central import script for Python algorithms, providing immediate access to the entire LEAN API surface and .NET namespaces.

### Import Mechanism and Assembly Loading
The script dynamically locates the directory containing execution files, adds it to `sys.path`, and uses `clr.AddReference` to load all `QuantConnect.*.dll` assemblies found in the environment [Common/AlgorithmImports.py:17-31](). It then performs bulk imports of foundational namespaces, mathematics, datetime utilities, and framework components.

| Namespace / Module | Code Entity / Scope |
|--------------------|---------------------|
| `System` | Base .NET primitives and types [Common/AlgorithmImports.py:32-34]() |
| `QuantConnect` | Core trading classes (`Symbol`, `QCAlgorithm`) [Common/AlgorithmImports.py:35-36]() |
| `QuantConnect.Data` | Data structures (`Slice`, `BaseData`, `TradeBar`, `QuoteBar`) [Common/AlgorithmImports.py:38-39]() |
| `QuantConnect.Orders` | Order execution and ticket management [Common/AlgorithmImports.py:39-40]() |
| `QuantConnect.Indicators` | Technical indicator library [Common/AlgorithmImports.py:50-51]() |
| `QuantConnect.Algorithm.Framework` | Modular algorithm framework (Alpha, Portfolio, Execution, Risk) [Common/AlgorithmImports.py:72-88]() |

Sources: [Common/AlgorithmImports.py:1-108]()

---

## AlgorithmPythonWrapper

The `AlgorithmPythonWrapper` class is the critical adapter that allows Python algorithms to integrate with the C# LEAN engine. It implements the `IAlgorithm` interface while delegating calls to the underlying Python algorithm instance.

### Wrapper Implementation and Dual Reference

The `AlgorithmPythonWrapper` maintains references to the Python algorithm object (`Instance`) and its base C# representation (`_baseAlgorithm`), enabling method dispatch and direct property access without crossing the Python.NET boundary repeatedly.

```mermaid
classDiagram
    class IAlgorithm {
        <<interface>>
        +Initialize()
        +OnData(Slice)
    }
    class AlgorithmPythonWrapper {
        -PyObject Instance
        -QCAlgorithm _baseAlgorithm
        -dynamic _onData
        -dynamic _onOrderEvent
        +Initialize()
        +OnData(Slice)
    }
    class QCAlgorithm {
        +Portfolio
        +Securities
        +Transactions
    }
    IAlgorithm <|.. AlgorithmPythonWrapper
    AlgorithmPythonWrapper --> QCAlgorithm : _baseAlgorithm
    AlgorithmPythonWrapper --> PyObject : Instance
```

### Method Dispatch and Interop Helpers
LEAN provides helper utilities in `PythonUtil` to bridge delegates and functions between C# and Python, such as converting Python callables into strongly typed actions or functions (`ToAction`, `ToFunc`, `ToCoarseFundamentalSelector`) [Common/Util/PythonUtil.cs:48-154]().

Sources: [Common/Util/PythonUtil.cs:31-154]()

---

## C#-Python Interoperability & Pandas Conversion

LEAN provides robust bridge components to ensure seamless data conversion and serialization between C# objects and Python runtime structures.

### Pandas Integration (`PandasConverter` and `PandasData`)
The `PandasConverter` class transforms collections of LEAN data (`Slice`, `IBaseData`, or indicator histories) into `pandas.DataFrame` instances [Common/Python/PandasConverter.cs:28-113]().

```mermaid
flowchart TD
    CSharpData["C# Data Enumerable\n(IEnumerable<Slice> / IBaseData)"] --> PandasConverter["PandasConverter\nGetDataFrame()"]
    PandasConverter --> PandasData["PandasData\nMapper & Index Builder"]
    PandasData --> PythonGIL["Acquire Py.GIL()"]
    PythonGIL --> PyDataFrame["pandas.DataFrame\n(MultiIndex Support: Symbol, Time, Expiry)"]

    style PandasConverter fill:#f9f9f9
    style PandasData fill:#f9f9f9
```

- **`PandasData`**: Organizes data fields into pandas Series and configures multi-level indices depending on asset type (e.g., 2 levels for equities, 3 levels for futures, 5 levels for options) [Common/Python/PandasData.cs:33-157]().
- **`GetIndicatorDataFrame`**: Converts dictionaries of indicator data points into structured DataFrames with optional dynamic properties [Common/Python/PandasConverter.cs:86-113]().

Sources: [Common/Python/PandasConverter.cs:30-154](), [Common/Python/PandasData.cs:33-157](), [Tests/Python/PandasConverterTests.cs:40-116]()

---

## Python Environment Setup

The LEAN engine requires a properly configured Python environment to execute algorithms successfully.

### Environment Configuration & Execution
- **`PYTHONNET_PYDLL`**: Must point to the shared library of the target Python installation (e.g., `libpython3.11.so` or `python311.dll`) so that Python.NET can initialize the embedded interpreter.
- **Exception Parsing**: `PythonUtil` includes helper methods like `PythonExceptionMessageParser` to clean up stack traces and adjust line numbers so that Python runtime errors map correctly back to user script files [Common/Util/PythonUtil.cs:33-122]().

Sources: [Common/Util/PythonUtil.cs:31-122]()

---

## Implementation Details: Algorithm Manager Loop

The `AlgorithmManager` handles the execution time-step loop. When executing a Python algorithm, it interacts with the algorithm wrapper under GIL protection.

```mermaid
sequenceDiagram
    participant AM as AlgorithmManager
    participant PW as AlgorithmPythonWrapper
    participant PY as Python Runtime
    
    AM->>PW: OnData(Slice)
    PW->>PW: Acquire Py.GIL()
    PW->>PY: Invoke Python OnData(data)
    PY-->>PW: Execution Complete
    PW-->>AM: Return
```

- **Thread Safety**: All invocations entering Python land acquire the GIL via `Py.GIL()` context managers [Common/Python/PandasData.cs:96-116](), [Common/Python/PandasConverter.cs:40-47]().
- **Consolidators**: Python-defined consolidators integrate via wrapper classes like `DataConsolidatorPythonWrapper`, allowing custom Python consolidation logic to receive tick and bar data seamlessly [Tests/Python/DataConsolidatorPythonWrapperTests.cs:33-77]().

Sources: [Common/Python/PandasData.cs:96-116](), [Common/Python/PandasConverter.cs:38-47](), [Tests/Python/DataConsolidatorPythonWrapperTests.cs:33-110]()

---

# Page: Indicators Framework

# Indicators Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/CompositeIndicatorWorksAsExpectedRegressionAlgorithm.cs](Algorithm.CSharp/CompositeIndicatorWorksAsExpectedRegressionAlgorithm.cs)
- [Algorithm.CSharp/ConsolidatorRollingWindowRegressionAlgorithm.cs](Algorithm.CSharp/ConsolidatorRollingWindowRegressionAlgorithm.cs)
- [Algorithm.CSharp/FutureOptionIndicatorsRegressionAlgorithm.cs](Algorithm.CSharp/FutureOptionIndicatorsRegressionAlgorithm.cs)
- [Algorithm.CSharp/IndexOptionIndicatorsRegressionAlgorithm.cs](Algorithm.CSharp/IndexOptionIndicatorsRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionIndicatorsRegressionAlgorithm.cs](Algorithm.CSharp/OptionIndicatorsRegressionAlgorithm.cs)
- [Algorithm.CSharp/SecuritySessionRegressionAlgorithm.cs](Algorithm.CSharp/SecuritySessionRegressionAlgorithm.cs)
- [Algorithm.Python/CompositeIndicatorWorksAsExpectedRegressionAlgorithm.py](Algorithm.Python/CompositeIndicatorWorksAsExpectedRegressionAlgorithm.py)
- [Algorithm.Python/ConsolidatorRollingWindowRegressionAlgorithm.py](Algorithm.Python/ConsolidatorRollingWindowRegressionAlgorithm.py)
- [Algorithm.Python/CustomIndicatorWithExtensionAlgorithm.py](Algorithm.Python/CustomIndicatorWithExtensionAlgorithm.py)
- [Algorithm.Python/IndicatorExtensionsSMAWithCustomIndicatorsRegressionAlgorithm.py](Algorithm.Python/IndicatorExtensionsSMAWithCustomIndicatorsRegressionAlgorithm.py)
- [Algorithm.Python/OptionIndicatorsRegressionAlgorithm.py](Algorithm.Python/OptionIndicatorsRegressionAlgorithm.py)
- [Algorithm.Python/SecuritySessionRegressionAlgorithm.py](Algorithm.Python/SecuritySessionRegressionAlgorithm.py)
- [Algorithm/CandlestickPatterns.cs](Algorithm/CandlestickPatterns.cs)
- [Algorithm/QCAlgorithm.Indicators.cs](Algorithm/QCAlgorithm.Indicators.cs)
- [Common/Data/Consolidators/SessionConsolidator.cs](Common/Data/Consolidators/SessionConsolidator.cs)
- [Common/Data/Market/Session.cs](Common/Data/Market/Session.cs)
- [Common/Data/Market/SessionBar.cs](Common/Data/Market/SessionBar.cs)
- [Common/Indicators/IIndicator.cs](Common/Indicators/IIndicator.cs)
- [Common/Indicators/RollingWindow.cs](Common/Indicators/RollingWindow.cs)
- [Common/Indicators/WindowBase.cs](Common/Indicators/WindowBase.cs)
- [Common/Messages/Messages.Indicators.cs](Common/Messages/Messages.Indicators.cs)
- [Common/Securities/IndexOption/IndexOptionSymbol.cs](Common/Securities/IndexOption/IndexOptionSymbol.cs)
- [Common/Securities/Option/OptionSymbol.cs](Common/Securities/Option/OptionSymbol.cs)
- [Indicators/AdvanceDeclineDifference.cs](Indicators/AdvanceDeclineDifference.cs)
- [Indicators/AdvanceDeclineIndicator.cs](Indicators/AdvanceDeclineIndicator.cs)
- [Indicators/AdvanceDeclineRatio.cs](Indicators/AdvanceDeclineRatio.cs)
- [Indicators/AdvanceDeclineVolumeRatio.cs](Indicators/AdvanceDeclineVolumeRatio.cs)
- [Indicators/ArmsIndex.cs](Indicators/ArmsIndex.cs)
- [Indicators/CandlestickPatterns/AbandonedBaby.cs](Indicators/CandlestickPatterns/AbandonedBaby.cs)
- [Indicators/CandlestickPatterns/AdvanceBlock.cs](Indicators/CandlestickPatterns/AdvanceBlock.cs)
- [Indicators/CandlestickPatterns/DarkCloudCover.cs](Indicators/CandlestickPatterns/DarkCloudCover.cs)
- [Indicators/CandlestickPatterns/EveningDojiStar.cs](Indicators/CandlestickPatterns/EveningDojiStar.cs)
- [Indicators/CandlestickPatterns/EveningStar.cs](Indicators/CandlestickPatterns/EveningStar.cs)
- [Indicators/CandlestickPatterns/MatHold.cs](Indicators/CandlestickPatterns/MatHold.cs)
- [Indicators/CandlestickPatterns/MorningDojiStar.cs](Indicators/CandlestickPatterns/MorningDojiStar.cs)
- [Indicators/CandlestickPatterns/RiseFallThreeMethods.cs](Indicators/CandlestickPatterns/RiseFallThreeMethods.cs)
- [Indicators/CandlestickPatterns/Takuri.cs](Indicators/CandlestickPatterns/Takuri.cs)
- [Indicators/CandlestickPatterns/TasukiGap.cs](Indicators/CandlestickPatterns/TasukiGap.cs)
- [Indicators/CandlestickPatterns/ThreeBlackCrows.cs](Indicators/CandlestickPatterns/ThreeBlackCrows.cs)
- [Indicators/CandlestickPatterns/ThreeInside.cs](Indicators/CandlestickPatterns/ThreeInside.cs)
- [Indicators/CandlestickPatterns/ThreeLineStrike.cs](Indicators/CandlestickPatterns/ThreeLineStrike.cs)
- [Indicators/CandlestickPatterns/ThreeOutside.cs](Indicators/CandlestickPatterns/ThreeOutside.cs)
- [Indicators/CandlestickPatterns/ThreeStarsInSouth.cs](Indicators/CandlestickPatterns/ThreeStarsInSouth.cs)
- [Indicators/CandlestickPatterns/ThreeWhiteSoldiers.cs](Indicators/CandlestickPatterns/ThreeWhiteSoldiers.cs)
- [Indicators/CandlestickPatterns/Thrusting.cs](Indicators/CandlestickPatterns/Thrusting.cs)
- [Indicators/CandlestickPatterns/Tristar.cs](Indicators/CandlestickPatterns/Tristar.cs)
- [Indicators/CandlestickPatterns/TwoCrows.cs](Indicators/CandlestickPatterns/TwoCrows.cs)
- [Indicators/CandlestickPatterns/UniqueThreeRiver.cs](Indicators/CandlestickPatterns/UniqueThreeRiver.cs)
- [Indicators/CandlestickPatterns/UpDownGapThreeMethods.cs](Indicators/CandlestickPatterns/UpDownGapThreeMethods.cs)
- [Indicators/CandlestickPatterns/UpsideGapTwoCrows.cs](Indicators/CandlestickPatterns/UpsideGapTwoCrows.cs)
- [Indicators/ChaikinMoneyFlow.cs](Indicators/ChaikinMoneyFlow.cs)
- [Indicators/CompositeIndicator.cs](Indicators/CompositeIndicator.cs)
- [Indicators/ConstantIndicator.cs](Indicators/ConstantIndicator.cs)
- [Indicators/Delta.cs](Indicators/Delta.cs)
- [Indicators/DerivativeOscillator.cs](Indicators/DerivativeOscillator.cs)
- [Indicators/FilteredIdentity.cs](Indicators/FilteredIdentity.cs)
- [Indicators/Identity.cs](Indicators/Identity.cs)
- [Indicators/ImpliedVolatility.cs](Indicators/ImpliedVolatility.cs)
- [Indicators/Indicator.cs](Indicators/Indicator.cs)
- [Indicators/IndicatorBase.Operators.cs](Indicators/IndicatorBase.Operators.cs)
- [Indicators/IndicatorBase.cs](Indicators/IndicatorBase.cs)
- [Indicators/IndicatorExtensions.cs](Indicators/IndicatorExtensions.cs)
- [Indicators/IntradayVwap.cs](Indicators/IntradayVwap.cs)
- [Indicators/LeastSquaresMovingAverageWithReference.cs](Indicators/LeastSquaresMovingAverageWithReference.cs)
- [Indicators/McClellanOscillator.cs](Indicators/McClellanOscillator.cs)
- [Indicators/McClellanSummationIndex.cs](Indicators/McClellanSummationIndex.cs)
- [Indicators/OptionGreekIndicatorBase.cs](Indicators/OptionGreekIndicatorBase.cs)
- [Indicators/OptionGreekIndicatorsHelper.cs](Indicators/OptionGreekIndicatorsHelper.cs)
- [Indicators/OptionIndicatorBase.cs](Indicators/OptionIndicatorBase.cs)
- [Indicators/ResetCompositeIndicator.cs](Indicators/ResetCompositeIndicator.cs)
- [Indicators/TimeSeriesForecast.cs](Indicators/TimeSeriesForecast.cs)
- [Indicators/VolumeWeightedAveragePriceIndicator.cs](Indicators/VolumeWeightedAveragePriceIndicator.cs)
- [Indicators/WindowIdentity.cs](Indicators/WindowIdentity.cs)
- [Indicators/WindowIndicator.cs](Indicators/WindowIndicator.cs)
- [Tests/Algorithm/AlgorithmIndicatorsTests.cs](Tests/Algorithm/AlgorithmIndicatorsTests.cs)
- [Tests/Common/Data/SessionConsolidatorTests.cs](Tests/Common/Data/SessionConsolidatorTests.cs)
- [Tests/Common/Securities/Options/OptionSymbolTests.cs](Tests/Common/Securities/Options/OptionSymbolTests.cs)
- [Tests/Engine/RealTime/LiveTradingRealTimeHandlerTests.cs](Tests/Engine/RealTime/LiveTradingRealTimeHandlerTests.cs)
- [Tests/Indicators/AdvanceDeclineDifferenceTests.cs](Tests/Indicators/AdvanceDeclineDifferenceTests.cs)
- [Tests/Indicators/AdvanceDeclineRatioTests.cs](Tests/Indicators/AdvanceDeclineRatioTests.cs)
- [Tests/Indicators/AdvanceDeclineRatioVolumeTests.cs](Tests/Indicators/AdvanceDeclineRatioVolumeTests.cs)
- [Tests/Indicators/ArmsIndexTests.cs](Tests/Indicators/ArmsIndexTests.cs)
- [Tests/Indicators/CandlestickPatterns/CandlestickPatternTests.cs](Tests/Indicators/CandlestickPatterns/CandlestickPatternTests.cs)
- [Tests/Indicators/CompositeIndicatorTests.cs](Tests/Indicators/CompositeIndicatorTests.cs)
- [Tests/Indicators/DeltaTests.cs](Tests/Indicators/DeltaTests.cs)
- [Tests/Indicators/FilteredIdentityTests.cs](Tests/Indicators/FilteredIdentityTests.cs)
- [Tests/Indicators/IdentityTests.cs](Tests/Indicators/IdentityTests.cs)
- [Tests/Indicators/ImpliedVolatilityTests.cs](Tests/Indicators/ImpliedVolatilityTests.cs)
- [Tests/Indicators/IndicatorExtensionsTests.cs](Tests/Indicators/IndicatorExtensionsTests.cs)
- [Tests/Indicators/IndicatorTests.cs](Tests/Indicators/IndicatorTests.cs)
- [Tests/Indicators/IntradayVwapTests.cs](Tests/Indicators/IntradayVwapTests.cs)
- [Tests/Indicators/LeastSquaresMovingAverageWithReferenceTests.cs](Tests/Indicators/LeastSquaresMovingAverageWithReferenceTests.cs)
- [Tests/Indicators/McClellanIndicatorsTestHelper.cs](Tests/Indicators/McClellanIndicatorsTestHelper.cs)
- [Tests/Indicators/McClellanOscillatorTests.cs](Tests/Indicators/McClellanOscillatorTests.cs)
- [Tests/Indicators/McClellanSummationIndexTests.cs](Tests/Indicators/McClellanSummationIndexTests.cs)
- [Tests/Indicators/OptionBaseIndicatorTests.cs](Tests/Indicators/OptionBaseIndicatorTests.cs)
- [Tests/Indicators/ResetCompositeIndicatorTests.cs](Tests/Indicators/ResetCompositeIndicatorTests.cs)
- [Tests/Indicators/RollingWindowTests.cs](Tests/Indicators/RollingWindowTests.cs)
- [Tests/Indicators/SessionTests.cs](Tests/Indicators/SessionTests.cs)
- [Tests/Indicators/TimeSeriesForecastTests.cs](Tests/Indicators/TimeSeriesForecastTests.cs)
- [Tests/Indicators/VolumeWeightedAveragePriceIndicatorTests.cs](Tests/Indicators/VolumeWeightedAveragePriceIndicatorTests.cs)
- [Tests/Indicators/WindowIdentityTests.cs](Tests/Indicators/WindowIdentityTests.cs)
- [Tests/TestData/bi_datatest.csv](Tests/TestData/bi_datatest.csv)
- [Tests/TestData/mcclellan_data.csv](Tests/TestData/mcclellan_data.csv)
- [Tests/TestData/spy_tsf.csv](Tests/TestData/spy_tsf.csv)
- [Tests/TestData/spy_with_vwap.txt](Tests/TestData/spy_with_vwap.txt)

</details>



## Purpose and Scope

The Indicators Framework provides a comprehensive infrastructure for creating, managing, calculating, and warming up technical indicators, candlestick patterns, and option pricing Greeks within LEAN algorithms. The framework hosts over 200 technical analysis indicators, including standard moving averages, momentum oscillators, advanced volume indicators, and broad market statistics (such as Advance-Decline lines). It also includes sophisticated option valuation models implementing Implied Volatility (IV) and the complete suite of option Greeks (Delta, Gamma, Vega, Theta, Rho). Key components include thread-safe `RollingWindow` buffers, automated history warm-up mechanisms, and extension methods for indicator arithmetic and composition.

Sources: [Algorithm/QCAlgorithm.Indicators.cs:30-94](), [Indicators/IndicatorBase.cs:26-29](), [Common/Indicators/RollingWindow.cs:25-28]()

## Core Framework Architecture

The framework is rooted in `IndicatorBase` [Indicators/IndicatorBase.cs:28](), an abstract class inheriting from `WindowIndicator` and implementing `IIndicator`. It manages sample counts, current and previous `IndicatorDataPoint` states, update events, and data consolidator registrations [Indicators/IndicatorBase.cs:30-66]().

### Core Indicator Class Hierarchy (Natural Language to Code Space Bridge)

The following diagram maps high-level indicator architectural concepts to their precise concrete and abstract class entities within the LEAN codebase.

```mermaid
classDiagram
    class "Interface" as IIndicator {
        <<interface>>
        +Update(IBaseData input) bool
        +Reset() void
        +IsReady bool
    }
    class "Base Class" as IndicatorBase {
        +Name: string
        +Current: IndicatorDataPoint
        +Previous: IndicatorDataPoint
        +Samples: long
        +Update(IBaseData input) bool
        +Reset() void
    }
    class "Single Value Indicator" as Indicator {
        #ComputeNextValue(IBaseData input) decimal
    }
    class "Buffered Window Indicator" as WindowIndicator {
        +Period: int
    }
    class "Option Base" as OptionIndicatorBase {
        +Price: IndicatorBase
        +UnderlyingPrice: IndicatorBase
    }
    class "Greeks Base" as OptionGreeksIndicatorBase {
        +ImpliedVolatility: ImpliedVolatility
    }

    IIndicator <|-- IndicatorBase : "implements"
    IndicatorBase <|-- Indicator : "inherits"
    Indicator <|-- WindowIndicator : "inherits"
    IndicatorBase <|-- OptionIndicatorBase : "inherits"
    OptionIndicatorBase <|-- OptionGreeksIndicatorBase : "inherits"
```

Sources: [Indicators/IndicatorBase.cs:28-66](), [Indicators/OptionGreekIndicatorBase.cs:26]()

### Indicator Data Flow and Update Mechanism

Indicators update asynchronously as data arrives from `IDataConsolidator` instances registered via `QCAlgorithm` or manually via `Update()`.

```mermaid
sequenceDiagram
    participant Alg as "QCAlgorithm"
    participant Consolidator as "IDataConsolidator"
    participant Ind as "IndicatorBase"
    participant Win as "RollingWindow"

    Alg->>Ind: "Update(IBaseData input)"
    Ind->>Ind: "ValidateAndComputeNextValue()"
    Ind->>Win: "Add(IndicatorDataPoint)"
    Ind->>Ind: "OnUpdated(IndicatorDataPoint consolidated)"
    Ind-->>Alg: "Return IsReady boolean"
```

Sources: [Indicators/IndicatorBase.cs:90-102](), [Indicators/IndicatorExtensions.cs:37-40]()

## Rolling Windows and State Management

Data series and recent historical values within indicators are managed via `RollingWindow<T>` [Common/Indicators/RollingWindow.cs:45](). It provides thread-safe list-access semantics where index `0` represents the most recent entry, and positive/negative indexing retrieves past values [Common/Indicators/RollingWindow.cs:49-202]().

| Property / Method | Description | Source File Reference |
|-------------------|-------------|------------------------|
| `Size` | Gets or sets the capacity of the window. | [Common/Indicators/RollingWindow.cs:77-95]() |
| `Count` | Gets the current number of elements in the window. | [Common/Indicators/RollingWindow.cs:98-114]() |
| `Samples` | Gets the total number of items added over lifetime. | [Common/Indicators/RollingWindow.cs:117-133]() |
| `MostRecentlyRemoved` | Retrieves the element that just fell off the back of the window. | [Common/Indicators/RollingWindow.cs:136-160]() |
| `this[int i]` | Indexer supporting 0-based recent access and negative indexing. | [Common/Indicators/RollingWindow.cs:168-203]() |

Sources: [Common/Indicators/RollingWindow.cs:45-203]()

## Technical Indicators and Candlestick Patterns

LEAN provides over 200 technical indicators invoked directly from `QCAlgorithm` (e.g., `ABANDS`, `AD`, `ADOSC`) [Algorithm/QCAlgorithm.Indicators.cs:86-130]() and candlestick pattern detectors (e.g., `TwoCrows`, `ThreeBlackCrows`) [Algorithm/CandlestickPatterns.cs:48-70]().

### Indicator Composition & Operator Overloading

Indicators can be combined using extension methods defined in `IndicatorExtensions` [Indicators/IndicatorExtensions.cs:27]().

```mermaid
graph TD
    subgraph "Composition Layer"
        Left[IndicatorBase Left] --> Plus[Plus / Minus / Times / Divide]
        Right[IndicatorBase Right] --> Plus
        Constant[Decimal Constant] --> Plus
        Value[IndicatorBase Value] --> Weighted[WeightedBy Indicator Weight]
        Weight[IndicatorBase Weight] --> Weighted
    end
    Plus --> Comp[CompositeIndicator]
    Weighted --> Comp
```

Sources: [Indicators/IndicatorExtensions.cs:72-149]()

## Option Indicators, Greeks, and Implied Volatility

Options and derivatives rely on specialized indicator base classes that interface with option pricing models (`OptionPricingModelType`), risk-free rate models (`IRiskFreeInterestRateModel`), and dividend yield models (`IDividendYieldModel`).

### Option Greeks Architecture (Natural Language to Code Space Bridge)

```mermaid
classDiagram
    class OptionIndicatorBase {
        +Symbol Option
        +IRiskFreeInterestRateModel RiskFreeRateModel
        +IDividendYieldModel DividendYieldModel
    }
    class OptionGreeksIndicatorBase {
        +ImpliedVolatility ImpliedVolatility
    }
    class Delta {
        #ComputeNextValue(TradeBar input) decimal
    }
    class Gamma {
        #ComputeNextValue(TradeBar input) decimal
    }
    class ImpliedVolatility {
        +CalculateVolatility(...) decimal
    }

    OptionIndicatorBase <|-- OptionGreeksIndicatorBase : "inherits"
    OptionGreeksIndicatorBase <|-- Delta : "inherits"
    OptionGreeksIndicatorBase <|-- Gamma : "inherits"
    OptionGreeksIndicatorBase *-- ImpliedVolatility : "owns"
```

Sources: [Indicators/OptionGreekIndicatorBase.cs:26-63](), [Indicators/OptionIndicatorBase.cs:25]()

## Indicator Warmup Mechanisms

To eliminate lookahead bias and ensure indicators are fully initialized (`IsReady == true`) before algorithm execution begins, LEAN supports automated and manual warmup.

### Automatic Indicator Warmup
When `Settings.AutomaticIndicatorWarmUp` is enabled, indicators created via `QCAlgorithm` factory methods automatically inspect their required history requirements (`WarmUpPeriod`) and query historical data providers.

```csharp
_algorithm.Settings.AutomaticIndicatorWarmUp = true;
var indicator = _algorithm.ABANDS(Symbols.SPY, 20);
// indicator.IsReady is true upon initialization
```

Sources: [Algorithm/QCAlgorithm.Indicators.cs:60-73](), [Tests/Algorithm/AlgorithmIndicatorsTests.cs:55-68]()

### Historical Indicator Data (`IndicatorHistory`)
Algorithms and research notebooks can fetch historical values for any indicator over a specific date range or time span using `IndicatorHistory()` [Tests/Algorithm/AlgorithmIndicatorsTests.cs:110-146]().

Sources: [Tests/Algorithm/AlgorithmIndicatorsTests.cs:110-152]()

---

# Page: Algorithm Framework

# Algorithm Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/CompositeRiskManagementModelFrameworkAlgorithm.cs](Algorithm.CSharp/CompositeRiskManagementModelFrameworkAlgorithm.cs)
- [Algorithm.CSharp/CustomSignalExportDemonstrationAlgorithm.cs](Algorithm.CSharp/CustomSignalExportDemonstrationAlgorithm.cs)
- [Algorithm.CSharp/IndexSecurityCanBeTradableRegressionAlgorithm.cs](Algorithm.CSharp/IndexSecurityCanBeTradableRegressionAlgorithm.cs)
- [Algorithm.CSharp/InsightTagAlphaRegressionAlgorithm.cs](Algorithm.CSharp/InsightTagAlphaRegressionAlgorithm.cs)
- [Algorithm.CSharp/MaximumDrawdownPercentPerSecurityFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/MaximumDrawdownPercentPerSecurityFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/MaximumDrawdownPercentPortfolioFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/MaximumDrawdownPercentPortfolioFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/MaximumUnrealizedProfitPercentPerSecurityFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/MaximumUnrealizedProfitPercentPerSecurityFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/PortfolioTargetTagsRegressionAlgorithm.cs](Algorithm.CSharp/PortfolioTargetTagsRegressionAlgorithm.cs)
- [Algorithm.CSharp/RegressionTests/Collective2IndexOptionAlgorithm.cs](Algorithm.CSharp/RegressionTests/Collective2IndexOptionAlgorithm.cs)
- [Algorithm.Framework/Alphas/ConstantAlphaModel.cs](Algorithm.Framework/Alphas/ConstantAlphaModel.cs)
- [Algorithm.Framework/Alphas/ConstantAlphaModel.py](Algorithm.Framework/Alphas/ConstantAlphaModel.py)
- [Algorithm.Framework/Alphas/EmaCrossAlphaModel.cs](Algorithm.Framework/Alphas/EmaCrossAlphaModel.cs)
- [Algorithm.Framework/Alphas/EmaCrossAlphaModel.py](Algorithm.Framework/Alphas/EmaCrossAlphaModel.py)
- [Algorithm.Framework/Alphas/HistoricalReturnsAlphaModel.py](Algorithm.Framework/Alphas/HistoricalReturnsAlphaModel.py)
- [Algorithm.Framework/Alphas/MacdAlphaModel.cs](Algorithm.Framework/Alphas/MacdAlphaModel.cs)
- [Algorithm.Framework/Alphas/MacdAlphaModel.py](Algorithm.Framework/Alphas/MacdAlphaModel.py)
- [Algorithm.Framework/Alphas/RsiAlphaModel.cs](Algorithm.Framework/Alphas/RsiAlphaModel.cs)
- [Algorithm.Framework/Alphas/RsiAlphaModel.py](Algorithm.Framework/Alphas/RsiAlphaModel.py)
- [Algorithm.Framework/Execution/StandardDeviationExecutionModel.cs](Algorithm.Framework/Execution/StandardDeviationExecutionModel.cs)
- [Algorithm.Framework/Execution/StandardDeviationExecutionModel.py](Algorithm.Framework/Execution/StandardDeviationExecutionModel.py)
- [Algorithm.Framework/Execution/VolumeWeightedAveragePriceExecutionModel.cs](Algorithm.Framework/Execution/VolumeWeightedAveragePriceExecutionModel.cs)
- [Algorithm.Framework/Execution/VolumeWeightedAveragePriceExecutionModel.py](Algorithm.Framework/Execution/VolumeWeightedAveragePriceExecutionModel.py)
- [Algorithm.Framework/Portfolio/AccumulativeInsightPortfolioConstructionModel.cs](Algorithm.Framework/Portfolio/AccumulativeInsightPortfolioConstructionModel.cs)
- [Algorithm.Framework/Portfolio/AccumulativeInsightPortfolioConstructionModel.py](Algorithm.Framework/Portfolio/AccumulativeInsightPortfolioConstructionModel.py)
- [Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.cs](Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.cs)
- [Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py](Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py)
- [Algorithm.Framework/Portfolio/ConfidenceWeightedPortfolioConstructionModel.cs](Algorithm.Framework/Portfolio/ConfidenceWeightedPortfolioConstructionModel.cs)
- [Algorithm.Framework/Portfolio/ConfidenceWeightedPortfolioConstructionModel.py](Algorithm.Framework/Portfolio/ConfidenceWeightedPortfolioConstructionModel.py)
- [Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.cs](Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.cs)
- [Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.py](Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.py)
- [Algorithm.Framework/Portfolio/InsightWeightingPortfolioConstructionModel.cs](Algorithm.Framework/Portfolio/InsightWeightingPortfolioConstructionModel.cs)
- [Algorithm.Framework/Portfolio/InsightWeightingPortfolioConstructionModel.py](Algorithm.Framework/Portfolio/InsightWeightingPortfolioConstructionModel.py)
- [Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.cs](Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.cs)
- [Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py](Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py)
- [Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.cs](Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.cs)
- [Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.py](Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.py)
- [Algorithm.Framework/Risk/MaximumDrawdownPercentPortfolio.cs](Algorithm.Framework/Risk/MaximumDrawdownPercentPortfolio.cs)
- [Algorithm.Framework/Risk/MaximumDrawdownPercentPortfolio.py](Algorithm.Framework/Risk/MaximumDrawdownPercentPortfolio.py)
- [Algorithm.Framework/Risk/MaximumSectorExposureRiskManagementModel.cs](Algorithm.Framework/Risk/MaximumSectorExposureRiskManagementModel.cs)
- [Algorithm.Framework/Risk/MaximumSectorExposureRiskManagementModel.py](Algorithm.Framework/Risk/MaximumSectorExposureRiskManagementModel.py)
- [Algorithm.Framework/Risk/MaximumUnrealizedProfitPercentPerSecurity.cs](Algorithm.Framework/Risk/MaximumUnrealizedProfitPercentPerSecurity.cs)
- [Algorithm.Framework/Risk/MaximumUnrealizedProfitPercentPerSecurity.py](Algorithm.Framework/Risk/MaximumUnrealizedProfitPercentPerSecurity.py)
- [Algorithm.Python/AccumulativeInsightPortfolioRegressionAlgorithm.py](Algorithm.Python/AccumulativeInsightPortfolioRegressionAlgorithm.py)
- [Algorithm.Python/AddUniverseSelectionModelAlgorithm.py](Algorithm.Python/AddUniverseSelectionModelAlgorithm.py)
- [Algorithm.Python/BaseFrameworkRegressionAlgorithm.py](Algorithm.Python/BaseFrameworkRegressionAlgorithm.py)
- [Algorithm.Python/CompositeRiskManagementModelFrameworkAlgorithm.py](Algorithm.Python/CompositeRiskManagementModelFrameworkAlgorithm.py)
- [Algorithm.Python/EmaCrossAlphaModelFrameworkRegressionAlgorithm.py](Algorithm.Python/EmaCrossAlphaModelFrameworkRegressionAlgorithm.py)
- [Algorithm.Python/InsightTagAlphaRegressionAlgorithm.py](Algorithm.Python/InsightTagAlphaRegressionAlgorithm.py)
- [Algorithm.Python/MacdAlphaModelFrameworkRegressionAlgorithm.py](Algorithm.Python/MacdAlphaModelFrameworkRegressionAlgorithm.py)
- [Algorithm.Python/MaximumDrawdownPercentPerSecurityFrameworkRegressionAlgorithm.py](Algorithm.Python/MaximumDrawdownPercentPerSecurityFrameworkRegressionAlgorithm.py)
- [Algorithm.Python/MaximumDrawdownPercentPortfolioFrameworkRegressionAlgorithm.py](Algorithm.Python/MaximumDrawdownPercentPortfolioFrameworkRegressionAlgorithm.py)
- [Algorithm.Python/MaximumUnrealizedProfitPercentPerSecurityFrameworkRegressionAlgorithm.py](Algorithm.Python/MaximumUnrealizedProfitPercentPerSecurityFrameworkRegressionAlgorithm.py)
- [Algorithm.Python/PortfolioTargetTagsRegressionAlgorithm.py](Algorithm.Python/PortfolioTargetTagsRegressionAlgorithm.py)
- [Algorithm.Python/RsiAlphaModelFrameworkRegressionAlgorithm.py](Algorithm.Python/RsiAlphaModelFrameworkRegressionAlgorithm.py)
- [Algorithm/Alphas/CompositeAlphaModel.cs](Algorithm/Alphas/CompositeAlphaModel.cs)
- [Algorithm/ConstituentUniverseDefinitions.cs](Algorithm/ConstituentUniverseDefinitions.cs)
- [Algorithm/DollarVolumeUniverseDefinitions.cs](Algorithm/DollarVolumeUniverseDefinitions.cs)
- [Algorithm/Execution/ImmediateExecutionModel.cs](Algorithm/Execution/ImmediateExecutionModel.cs)
- [Algorithm/Execution/ImmediateExecutionModel.py](Algorithm/Execution/ImmediateExecutionModel.py)
- [Algorithm/Portfolio/PortfolioConstructionModel.cs](Algorithm/Portfolio/PortfolioConstructionModel.cs)
- [Algorithm/QCAlgorithm.Framework.Python.cs](Algorithm/QCAlgorithm.Framework.Python.cs)
- [Algorithm/QCAlgorithm.Framework.cs](Algorithm/QCAlgorithm.Framework.cs)
- [Algorithm/Risk/CompositeRiskManagementModel.cs](Algorithm/Risk/CompositeRiskManagementModel.cs)
- [Algorithm/Selection/CompositeUniverseSelectionModel.cs](Algorithm/Selection/CompositeUniverseSelectionModel.cs)
- [Common/Algorithm/Framework/Alphas/Analysis/InsightManager.cs](Common/Algorithm/Framework/Alphas/Analysis/InsightManager.cs)
- [Common/Algorithm/Framework/Alphas/Insight.cs](Common/Algorithm/Framework/Alphas/Insight.cs)
- [Common/Algorithm/Framework/Alphas/InsightScore.cs](Common/Algorithm/Framework/Alphas/InsightScore.cs)
- [Common/Algorithm/Framework/Alphas/Serialization/InsightJsonConverter.cs](Common/Algorithm/Framework/Alphas/Serialization/InsightJsonConverter.cs)
- [Common/Algorithm/Framework/Alphas/Serialization/SerializedInsight.cs](Common/Algorithm/Framework/Alphas/Serialization/SerializedInsight.cs)
- [Common/Algorithm/Framework/Portfolio/IPortfolioTarget.cs](Common/Algorithm/Framework/Portfolio/IPortfolioTarget.cs)
- [Common/Algorithm/Framework/Portfolio/PortfolioTargetCollection.cs](Common/Algorithm/Framework/Portfolio/PortfolioTargetCollection.cs)
- [Common/Algorithm/Framework/Portfolio/SignalExports/SignalExportManager.cs](Common/Algorithm/Framework/Portfolio/SignalExports/SignalExportManager.cs)
- [Common/Data/ConstantDividendYieldModel.cs](Common/Data/ConstantDividendYieldModel.cs)
- [Common/Data/DividendYieldProvider.cs](Common/Data/DividendYieldProvider.cs)
- [Common/Data/Fundamental/AssetClassificationHelper.cs](Common/Data/Fundamental/AssetClassificationHelper.cs)
- [Common/Data/IDividendYieldModel.cs](Common/Data/IDividendYieldModel.cs)
- [Common/Messages/Messages.Algorithm.Framework.Alphas.Analysis.cs](Common/Messages/Messages.Algorithm.Framework.Alphas.Analysis.cs)
- [Common/Messages/Messages.Algorithm.Framework.Alphas.cs](Common/Messages/Messages.Algorithm.Framework.Alphas.cs)
- [Common/Messages/Messages.Algorithm.Framework.Portfolio.cs](Common/Messages/Messages.Algorithm.Framework.Portfolio.cs)
- [Common/Messages/Messages.Benchmarks.cs](Common/Messages/Messages.Benchmarks.cs)
- [Common/Messages/Messages.Commands.cs](Common/Messages/Messages.Commands.cs)
- [Common/Messages/Messages.Orders.cs](Common/Messages/Messages.Orders.cs)
- [Common/Orders/OrderSizing.cs](Common/Orders/OrderSizing.cs)
- [Common/Orders/Serialization/OrderEventJsonConverter.cs](Common/Orders/Serialization/OrderEventJsonConverter.cs)
- [Common/Python/DividendYieldModelPythonWrapper.cs](Common/Python/DividendYieldModelPythonWrapper.cs)
- [Common/Python/RiskFreeInterestRateModelPythonWrapper.cs](Common/Python/RiskFreeInterestRateModelPythonWrapper.cs)
- [Common/StringExtensions.cs](Common/StringExtensions.cs)
- [Tests/Algorithm/Framework/Alphas/CommonAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/CommonAlphaModelTests.cs)
- [Tests/Algorithm/Framework/Alphas/ConstantAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/ConstantAlphaModelTests.cs)
- [Tests/Algorithm/Framework/Alphas/EmaCrossAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/EmaCrossAlphaModelTests.cs)
- [Tests/Algorithm/Framework/Alphas/InsightManagerTests.cs](Tests/Algorithm/Framework/Alphas/InsightManagerTests.cs)
- [Tests/Algorithm/Framework/Alphas/MacdAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/MacdAlphaModelTests.cs)
- [Tests/Algorithm/Framework/Alphas/RsiAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/RsiAlphaModelTests.cs)
- [Tests/Algorithm/Framework/Alphas/Serialization/InsightJsonConverterTests.cs](Tests/Algorithm/Framework/Alphas/Serialization/InsightJsonConverterTests.cs)
- [Tests/Algorithm/Framework/InsightTests.cs](Tests/Algorithm/Framework/InsightTests.cs)
- [Tests/Algorithm/Framework/Portfolio/AccumulativeInsightPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/AccumulativeInsightPortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/BaseWeightingPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/BaseWeightingPortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/ConfidenceWeightedPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/ConfidenceWeightedPortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/EqualWeightingPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/EqualWeightingPortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/InsightWeightingPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/InsightWeightingPortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/PortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/PortfolioConstructionModelTests.cs)
- [Tests/Algorithm/Framework/Portfolio/PortfolioTargetCollectionTests.cs](Tests/Algorithm/Framework/Portfolio/PortfolioTargetCollectionTests.cs)
- [Tests/Algorithm/Framework/Portfolio/SectorWeightingPortfolioConstructionModelTests.cs](Tests/Algorithm/Framework/Portfolio/SectorWeightingPortfolioConstructionModelTests.cs)
- [Tests/Common/Data/DividendYieldProviderTests.cs](Tests/Common/Data/DividendYieldProviderTests.cs)
- [Tests/Common/Scheduling/ScheduleManagerTests.cs](Tests/Common/Scheduling/ScheduleManagerTests.cs)
- [Tests/Common/StringExtensionsTests.cs](Tests/Common/StringExtensionsTests.cs)

</details>



## Purpose and Scope

The Algorithm Framework is a modular architecture for building algorithmic trading strategies by decomposing strategy logic into five independent, interchangeable components: **Universe Selection Models**, **Alpha Models**, **Portfolio Construction Models**, **Risk Management Models**, and **Execution Models**. This decoupled design promotes separation of concerns, enables code reusability across backtesting and live trading, and standardizes signal generation and execution.

This page documents the internal architecture, component lifecycle, data flow, and Python/C# integration of the algorithm framework within the `QuantConnect.Algorithm` namespace.

**Sources:** [Algorithm/QCAlgorithm.Framework.cs:31-81](), [Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.cs:25-32]()

## Framework Architecture

The Algorithm Framework operates as a sequential pipeline executed during each time step via the `QCAlgorithm.OnFrameworkData(Slice)` method. Each model type handles a specific phase of the decision-making lifecycle, transforming raw data into trade orders.

Framework Component Pipeline Architecture

```mermaid
graph LR
    subgraph "Pipeline Execution"
        Universe["IUniverseSelectionModel<br/>UniverseSelection"] -->|"Symbol[]"| Alpha["IAlphaModel<br/>Alpha"]
        Alpha -->|"Insight[]"| Portfolio["IPortfolioConstructionModel<br/>PortfolioConstruction"]
        Portfolio -->|"IPortfolioTarget[]"| Risk["IRiskManagementModel<br/>RiskManagement"]
        Risk -->|"IPortfolioTarget[]"| Exec["IExecutionModel<br/>Execution"]
        Exec -->|"Order Commands"| Orders["QCAlgorithm Execution Methods"]
    end
```

**Sources:** [Algorithm/QCAlgorithm.Framework.cs:48-79](), [Algorithm/QCAlgorithm.Framework.cs:106-170]()

## Core Components

### Alpha Models (`IAlphaModel`)

Alpha Models process market data and generate predictive trading signals encapsulated as `Insight` objects. The base interface requires implementing `Update(QCAlgorithm algorithm, Slice data)` and `OnSecuritiesChanged(QCAlgorithm algorithm, SecurityChanges changes)`.

Built-in implementations include rule-based and technical indicator models such as `RsiAlphaModel`, `MacdAlphaModel`, `EmaCrossAlphaModel`, and `ConstantAlphaModel`.

**Key Classes:**
- `Insight`: Defines a directional prediction for a security [Common/Algorithm/Framework/Alphas/Insight.cs:32]()
- `RsiAlphaModel`: Generates insights based on Wilder's Relative Strength Index [Algorithm.Framework/Alphas/RsiAlphaModel.py:18]()
- `InsightManager`: Tracks and scores active insights [Common/Algorithm/Framework/Alphas/Analysis/InsightManager.cs]()

**Sources:** [Common/Algorithm/Framework/Alphas/Insight.cs:32-126](), [Algorithm.Framework/Alphas/RsiAlphaModel.py:18-57]()

### Portfolio Construction Models (`IPortfolioConstructionModel`)

Portfolio Construction Models consume active insights from the `InsightManager` and transform them into target portfolio percentages or holdings via `CreateTargets(QCAlgorithm algorithm, IInsight[] insights)`.

- `EqualWeightingPortfolioConstructionModel`: Assigns uniform weights (`1/N`) to active securities based on `PortfolioBias` [Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.cs:31]()
- `MeanVarianceOptimizationPortfolioConstructionModel`: Computes modern portfolio theory optimal weights using historical return matrices and custom optimizers [Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py:21]()
- `BlackLittermanOptimizationPortfolioConstructionModel`: Incorporates views from multiple alpha models into equilibrium market returns [Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py:29]()
- `AccumulativeInsightPortfolioConstructionModel`: Increments position sizes incrementally based on active directional insights [Algorithm.Framework/Portfolio/AccumulativeInsightPortfolioConstructionModel.cs:37]()

**Sources:** [Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.cs:31-132](), [Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py:21-108](), [Algorithm.Framework/Portfolio/BlackLittermanOptimizationPortfolioConstructionModel.py:29-122]()

### Execution Models (`IExecutionModel`)

Execution Models accept portfolio targets (`IPortfolioTarget`) and manage order placement to reconcile current holdings with target holdings.

- `ImmediateExecutionModel`: Submits market orders immediately to achieve target quantities.
- `StandardDeviationExecutionModel`: Delays order entry until market prices reach a configured standard deviation threshold from the mean [Algorithm.Framework/Execution/StandardDeviationExecutionModel.cs:32-111]().
- `VolumeWeightedAveragePriceExecutionModel`: Executes orders gradually aligned with intraday volume profiles [Algorithm.Framework/Execution/VolumeWeightedAveragePriceExecutionModel.cs]()

**Sources:** [Algorithm.Framework/Execution/StandardDeviationExecutionModel.cs:32-111]()

### Risk Management Models (`IRiskManagementModel`)

Risk Management Models monitor active portfolio positions and can override or reduce portfolio targets to limit exposure or drawdowns (e.g., `MaximumDrawdownPercentPortfolio`, `MaximumDrawdownPercentPerSecurity`, and `MaximumSectorExposureRiskManagementModel`).

**Sources:** [Algorithm/QCAlgorithm.Framework.cs:79](), [Algorithm.Framework/Risk/MaximumDrawdownPercentPortfolio.cs](), [Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.cs]()

### Universe Selection Models (`IUniverseSelectionModel`)

Universe Selection Models supply tradeable assets to the framework. They can utilize static manual lists (`ManualUniverseSelectionModel`) or dynamic fundamental filtering (`FundamentalUniverseSelectionModel`, `DollarVolumeUniverseDefinitions`).

**Sources:** [Algorithm/QCAlgorithm.Framework.cs:49](), [Algorithm.Framework/Selection/FundamentalUniverseSelectionModel.cs:25]()

## Framework Integration with `QCAlgorithm`

The `QCAlgorithm` class coordinates framework execution during algorithm steps.

QCAlgorithm Framework Data Flow (`QCAlgorithm.Framework.cs`)

```mermaid
graph TB
    subgraph "QCAlgorithm Framework Invocation"
        Slice["QCAlgorithm.OnFrameworkData(Slice slice)"] --> Refresh["UniverseSelection.GetNextRefreshTimeUtc()"]
        Refresh --> Step["Insights.Step(UtcTime)"]
        Step --> HasData{"slice.HasData?"}
        HasData -->|Yes| Update["Alpha.Update(this, slice)"]
        Update --> Targets["PortfolioConstruction.CreateTargets(...)"]
        Targets --> Risk["RiskManagement.ManageRisk(...)"]
        Risk --> Execute["Execution.Execute(...)"]
    end
```

**Sources:** [Algorithm/QCAlgorithm.Framework.cs:86-185]()

## Python Interoperability

LEAN supports defining framework models directly in Python. Python classes subclass the corresponding framework base classes (`AlphaModel`, `PortfolioConstructionModel`, `ExecutionModel`, `RiskManagementModel`, `UniverseSelectionModel`) via Python.NET integration, overriding methods such as `update`, `determine_target_percent`, and `execute`.

**Sources:** [Algorithm.Framework/Alphas/RsiAlphaModel.py:18-57](), [Algorithm.Framework/Portfolio/EqualWeightingPortfolioConstructionModel.py:16-56]()

## Key Data Structures

### `Insight`

The `Insight` class represents a predictive trading signal generated by an alpha model [Common/Algorithm/Framework/Alphas/Insight.cs:25-33](). Key properties include:
- `Symbol`: Target security [Common/Algorithm/Framework/Alphas/Insight.cs:71]()
- `Type`: Prediction category (`Price`, `Volatility`) [Common/Algorithm/Framework/Alphas/Insight.cs:76]()
- `Direction`: Predicted movement (`Up`, `Down`, `Flat`) [Common/Algorithm/Framework/Alphas/Insight.cs:91]()
- `Period`: Expected time horizon [Common/Algorithm/Framework/Alphas/Insight.cs:96]()
- `Magnitude`: Predicted percentage change [Common/Algorithm/Framework/Alphas/Insight.cs:101]()
- `Confidence`: Model confidence score [Common/Algorithm/Framework/Alphas/Insight.cs:106]()

**Sources:** [Common/Algorithm/Framework/Alphas/Insight.cs:32-126]()

---

# Page: Event Scheduling

# Event Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/AddBetaIndicatorNewAssetsRegressionAlgorithm.cs](Algorithm.CSharp/AddBetaIndicatorNewAssetsRegressionAlgorithm.cs)
- [Algorithm.CSharp/AddBetaIndicatorRegressionAlgorithm.cs](Algorithm.CSharp/AddBetaIndicatorRegressionAlgorithm.cs)
- [Algorithm.CSharp/AutomaticIndicatorWarmupOptionIndicatorsMirrorContractsRegressionAlgorithm.cs](Algorithm.CSharp/AutomaticIndicatorWarmupOptionIndicatorsMirrorContractsRegressionAlgorithm.cs)
- [Algorithm.CSharp/CoinbaseCryptoYearMarketTradingRegressionAlgorithm.cs](Algorithm.CSharp/CoinbaseCryptoYearMarketTradingRegressionAlgorithm.cs)
- [Algorithm.CSharp/DefaultSchedulingSymbolRegressionAlgorithm.cs](Algorithm.CSharp/DefaultSchedulingSymbolRegressionAlgorithm.cs)
- [Algorithm.CSharp/HSIFutureDailyRegressionAlgorithm.cs](Algorithm.CSharp/HSIFutureDailyRegressionAlgorithm.cs)
- [Algorithm.CSharp/HSIFutureHourRegressionAlgorithm.cs](Algorithm.CSharp/HSIFutureHourRegressionAlgorithm.cs)
- [Algorithm.CSharp/NikkeiIndexRegressionAlgorithm.cs](Algorithm.CSharp/NikkeiIndexRegressionAlgorithm.cs)
- [Algorithm.CSharp/RegressionTests/CorrelationLastComputedValueRegressionAlgorithm.cs](Algorithm.CSharp/RegressionTests/CorrelationLastComputedValueRegressionAlgorithm.cs)
- [Algorithm.Python/DefaultSchedulingSymbolRegressionAlgorithm.py](Algorithm.Python/DefaultSchedulingSymbolRegressionAlgorithm.py)
- [Common/Scheduling/BaseScheduleRules.cs](Common/Scheduling/BaseScheduleRules.cs)
- [Common/Scheduling/DateRules.cs](Common/Scheduling/DateRules.cs)
- [Common/Scheduling/FluentScheduledEventBuilder.cs](Common/Scheduling/FluentScheduledEventBuilder.cs)
- [Common/Scheduling/IEventSchedule.cs](Common/Scheduling/IEventSchedule.cs)
- [Common/Scheduling/ScheduleManager.cs](Common/Scheduling/ScheduleManager.cs)
- [Common/Scheduling/ScheduledEvent.cs](Common/Scheduling/ScheduledEvent.cs)
- [Common/Scheduling/ScheduledEventException.cs](Common/Scheduling/ScheduledEventException.cs)
- [Common/Scheduling/TimeRules.cs](Common/Scheduling/TimeRules.cs)
- [Common/Time.cs](Common/Time.cs)
- [Data/index/ose/minute/n225/20210114_trade.zip](Data/index/ose/minute/n225/20210114_trade.zip)
- [Engine/RealTime/BacktestingRealTimeHandler.cs](Engine/RealTime/BacktestingRealTimeHandler.cs)
- [Engine/RealTime/IRealTimeHandler.cs](Engine/RealTime/IRealTimeHandler.cs)
- [Engine/RealTime/LiveTradingRealTimeHandler.cs](Engine/RealTime/LiveTradingRealTimeHandler.cs)
- [Indicators/Beta.cs](Indicators/Beta.cs)
- [Indicators/Correlation.cs](Indicators/Correlation.cs)
- [Indicators/Covariance.cs](Indicators/Covariance.cs)
- [Indicators/DualSymbolIndicator.cs](Indicators/DualSymbolIndicator.cs)
- [Indicators/MultiSymbolIndicator.cs](Indicators/MultiSymbolIndicator.cs)
- [Tests/Common/Scheduling/DateRulesTests.cs](Tests/Common/Scheduling/DateRulesTests.cs)
- [Tests/Common/Scheduling/ScheduledEventTests.cs](Tests/Common/Scheduling/ScheduledEventTests.cs)
- [Tests/Common/Scheduling/TimeRulesTests.cs](Tests/Common/Scheduling/TimeRulesTests.cs)
- [Tests/Common/Securities/Forex/ForexTests.cs](Tests/Common/Securities/Forex/ForexTests.cs)
- [Tests/Common/TimeTests.cs](Tests/Common/TimeTests.cs)
- [Tests/Indicators/AlphaIndicatorTests.cs](Tests/Indicators/AlphaIndicatorTests.cs)
- [Tests/Indicators/BetaIndicatorTests.cs](Tests/Indicators/BetaIndicatorTests.cs)
- [Tests/Indicators/CommonIndicatorTests.cs](Tests/Indicators/CommonIndicatorTests.cs)
- [Tests/Indicators/CorrelationPearsonTests.cs](Tests/Indicators/CorrelationPearsonTests.cs)
- [Tests/Indicators/CovarianceTests.cs](Tests/Indicators/CovarianceTests.cs)
- [Tests/TestData/spy_qqq_cov.csv](Tests/TestData/spy_qqq_cov.csv)

</details>



The Event Scheduling system provides a framework for scheduling algorithm events to run at specific dates and times during algorithm execution. This system allows algorithms to execute code on predetermined schedules such as market open, end of month, or custom intervals, rather than only responding to market data events.

## Architecture Overview

The Event Scheduling system consists of several core components that work together to define, schedule, and execute time-based events. The `ScheduleManager` acts as the primary interface for users, while the `IRealTimeHandler` implementations (`BacktestingRealTimeHandler` and `LiveTradingRealTimeHandler`) manage the actual execution loops.

Title: "Event Scheduling Architecture"
```mermaid
graph TB
    subgraph "Algorithm Interface"
        QCAlgorithm["QCAlgorithm"]
        Schedule["Schedule property"]
    end
    
    subgraph "Schedule Management"
        ScheduleManager["ScheduleManager"]
        DateRules["DateRules"]
        TimeRules["TimeRules"]
        BaseScheduleRules["BaseScheduleRules"]
    end
    
    subgraph "Event Definition"
        IDateRule["IDateRule interface"]
        ITimeRule["ITimeRule interface"]
        ScheduledEvent["ScheduledEvent"]
        FluentScheduledEventBuilder["FluentScheduledEventBuilder"]
    end
    
    subgraph "Execution Handlers"
        IRealTimeHandler["IRealTimeHandler"]
        BTRTH["BacktestingRealTimeHandler"]
        LTRTH["LiveTradingRealTimeHandler"]
    end
    
    QCAlgorithm --> Schedule
    Schedule --> ScheduleManager
    ScheduleManager --> DateRules
    ScheduleManager --> TimeRules
    DateRules --> BaseScheduleRules
    TimeRules --> BaseScheduleRules
    
    ScheduleManager --> FluentScheduledEventBuilder
    ScheduleManager --> ScheduledEvent
    
    ScheduleManager --> IRealTimeHandler
    IRealTimeHandler --> BTRTH
    IRealTimeHandler --> LTRTH
    
    BTRTH --> ScheduledEvent
    LTRTH --> ScheduledEvent
```
Sources: [Common/Scheduling/ScheduleManager.cs:30-59](), [Common/Scheduling/DateRules.cs:30-42](), [Common/Scheduling/TimeRules.cs:30-42](), [Engine/RealTime/LiveTradingRealTimeHandler.cs:33-35]()

## Core Components

### ScheduleManager
The `ScheduleManager` serves as the central coordinator [Common/Scheduling/ScheduleManager.cs:30-31](). It maintains a list of `_preInitializedEvents` if the execution engine isn't ready yet, ensuring events added during `Initialize()` are preserved until the `IRealTimeHandler` is available [Common/Scheduling/ScheduleManager.cs:61-86]().

| Component | Role | File Reference |
|-----------|------|----------------|
| `ScheduleManager` | High-level API for `QCAlgorithm.Schedule` | [Common/Scheduling/ScheduleManager.cs:30-31]() |
| `DateRules` | Factory for `IDateRule` objects | [Common/Scheduling/DateRules.cs:30-31]() |
| `TimeRules` | Factory for `ITimeRule` objects | [Common/Scheduling/TimeRules.cs:30-31]() |
| `ScheduledEvent` | The entity representing a recurring trigger | [Common/Scheduling/ScheduledEvent.cs:27-28]() |

Sources: [Common/Scheduling/ScheduleManager.cs:55-63](), [Common/Scheduling/ScheduleManager.cs:69-86]()

### RealTime Handlers
The engine uses different handlers depending on the environment:
*   **BacktestingRealTimeHandler**: Simulates time-based events by sorting them in a `List<ScheduledEvent>` and "fast-forwarding" as the backtest clock moves [Engine/RealTime/BacktestingRealTimeHandler.cs:32-35]().
*   **LiveTradingRealTimeHandler**: Runs a dedicated "RealTime Thread" that scans for triggers every second using `RealTimeProvider.Instance` [Engine/RealTime/LiveTradingRealTimeHandler.cs:93-120]().

Sources: [Engine/RealTime/BacktestingRealTimeHandler.cs:32-35](), [Engine/RealTime/LiveTradingRealTimeHandler.cs:93-120]()

## Date and Time Rules

### DateRules
`DateRules` define the specific days an event should fire [Common/Scheduling/DateRules.cs:27-31](). They are often symbol-aware, utilizing `MarketHoursDatabase` to skip holidays or weekends [Common/Scheduling/DateRules.cs:137-141]().

| Method | Logic |
|--------|-------|
| `EveryDay()` | Emits every calendar day [Common/Scheduling/DateRules.cs:118-121](). |
| `EveryDay(Symbol)` | Emits only on tradeable dates for the specific security [Common/Scheduling/DateRules.cs:137-141](). |
| `MonthStart(Symbol, offset)` | Emits the Nth tradeable day of the month [Common/Scheduling/DateRules.cs:158-160](). |
| `On(year, month, day)` | Emits a single specific date [Common/Scheduling/DateRules.cs:60-65](). |

Sources: [Common/Scheduling/DateRules.cs:118-121](), [Common/Scheduling/DateRules.cs:137-141](), [Tests/Common/Scheduling/DateRulesTests.cs:40-59]()

### TimeRules
`TimeRules` define the time of day the event triggers [Common/Scheduling/TimeRules.cs:27-31]().

| Method | Implementation Detail |
|--------|-----------------------|
| `At(TimeSpan)` | Converts a local time to UTC based on the algorithm's TimeZone [Common/Scheduling/TimeRules.cs:130-140](). |
| `AfterMarketOpen(Symbol, min)` | Queries `SecurityExchangeHours` for the symbol's open time [Tests/Common/Scheduling/TimeRulesTests.cs:70-82](). |
| `Every(TimeSpan)` | Generates a sequence of times separated by the interval [Common/Scheduling/TimeRules.cs:143-146](). |
| `Now` | Returns the current `Securities.UtcTime` [Common/Scheduling/TimeRules.cs:56-65](). |

Sources: [Common/Scheduling/TimeRules.cs:56-65](), [Common/Scheduling/TimeRules.cs:130-140](), [Common/Scheduling/TimeRules.cs:143-146]()

## Event Execution Flow

When a `ScheduledEvent` is added to the handler, it is tracked via an internal enumerator `_orderedEventUtcTimes` [Common/Scheduling/ScheduledEvent.cs:39-43]().

Title: "Scheduled Event Triggering (Backtesting)"
```mermaid
sequenceDiagram
    participant AM as AlgorithmManager
    participant BTRTH as BacktestingRealTimeHandler
    participant SE as ScheduledEvent
    participant ALGO as QCAlgorithm

    AM->>BTRTH: SetTime(currentUtc)
    BTRTH->>BTRTH: GetScheduledEventsSortedByTime()
    loop While NextEventUtcTime <= currentUtc
        BTRTH->>SE: Scan(currentUtc)
        SE->>ALGO: Invoke Callback/Action
        SE->>SE: MoveNext() to update NextEventUtcTime
        BTRTH->>BTRTH: SortFirstElement()
    end
```
Sources: [Engine/RealTime/BacktestingRealTimeHandler.cs:100-119](), [Common/Scheduling/ScheduledEvent.cs:152-185]()

## Resource Management and Limits

To prevent infinite loops or excessive resource consumption within scheduled events, LEAN uses limit result providers [Engine/RealTime/LiveTradingRealTimeHandler.cs:109-114](). 

*   **Time Monitoring**: Tracks how long a consumer (the event callback) takes to execute [Engine/RealTime/LiveTradingRealTimeHandler.cs:109]().
*   **Isolator Limits**: If an event runs outside allocated resource constraints, exceptions or runtime errors are logged against the algorithm [Engine/RealTime/LiveTradingRealTimeHandler.cs:111-114]().

Sources: [Engine/RealTime/LiveTradingRealTimeHandler.cs:109-114](), [Engine/RealTime/BacktestingRealTimeHandler.cs:108-115]()

## Fluent API for Scheduling

The `ScheduleManager` supports a fluent API through rule chaining and helper builders [Common/Scheduling/ScheduleManager.cs:128-158](). This allows for readable scheduling expressions:

```csharp
Schedule.Event("MyEvent")
    .EveryDay("SPY")
    .AfterMarketOpen("SPY", 10)
    .Run(() => { /* logic */ });
```

Sources: [Common/Scheduling/ScheduleManager.cs:128-158]()

## Implementation Details

### Backtesting Event Sorting
In backtesting, determinism is critical. When multiple events are scheduled for the exact same time, they are ordered by a unique ID assigned at creation to ensure they always fire in the same deterministic order across different runs [Engine/RealTime/BacktestingRealTimeHandler.cs:151-166]().

Sources: [Engine/RealTime/BacktestingRealTimeHandler.cs:151-166]()

### Live Trading Precision
In live trading, the `LiveTradingRealTimeHandler` waits until the next second boundary using `WaitTillNextSecond` to avoid high-CPU polling while maintaining 1-second precision for event triggers [Engine/RealTime/LiveTradingRealTimeHandler.cs:98-102](), [Engine/RealTime/LiveTradingRealTimeHandler.cs:168-171]().

Sources: [Engine/RealTime/LiveTradingRealTimeHandler.cs:98-102](), [Engine/RealTime/LiveTradingRealTimeHandler.cs:168-171]()

---

# Page: Historical Data Access

# Historical Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/HistoryAlgorithm.cs](Algorithm.CSharp/HistoryAlgorithm.cs)
- [Algorithm/QCAlgorithm.History.cs](Algorithm/QCAlgorithm.History.cs)
- [Algorithm/QCAlgorithm.Python.cs](Algorithm/QCAlgorithm.Python.cs)
- [Algorithm/QCAlgorithm.Universe.cs](Algorithm/QCAlgorithm.Universe.cs)
- [Common/Data/HistoryRequest.cs](Common/Data/HistoryRequest.cs)
- [Common/Data/HistoryRequestFactory.cs](Common/Data/HistoryRequestFactory.cs)
- [Common/Data/SliceExtensions.cs](Common/Data/SliceExtensions.cs)
- [Common/Data/UniverseSelection/FuncUniverse.cs](Common/Data/UniverseSelection/FuncUniverse.cs)
- [Common/Data/UniverseSelection/FuturesChainUniverse.cs](Common/Data/UniverseSelection/FuturesChainUniverse.cs)
- [Common/Data/UniverseSelection/OptionChainUniverse.cs](Common/Data/UniverseSelection/OptionChainUniverse.cs)
- [Common/Data/UniverseSelection/Universe.cs](Common/Data/UniverseSelection/Universe.cs)
- [Common/Data/UniverseSelection/UserDefinedUniverse.cs](Common/Data/UniverseSelection/UserDefinedUniverse.cs)
- [Common/Extensions.cs](Common/Extensions.cs)
- [Common/Messages/Messages.Algorithm.cs](Common/Messages/Messages.Algorithm.cs)
- [Engine/DataFeeds/FileSystemDataFeed.cs](Engine/DataFeeds/FileSystemDataFeed.cs)
- [Engine/DataFeeds/IDataFeed.cs](Engine/DataFeeds/IDataFeed.cs)
- [Engine/DataFeeds/LiveTradingDataFeed.cs](Engine/DataFeeds/LiveTradingDataFeed.cs)
- [Engine/DataFeeds/SubscriptionDataReader.cs](Engine/DataFeeds/SubscriptionDataReader.cs)
- [Engine/DataFeeds/UniverseSelection.cs](Engine/DataFeeds/UniverseSelection.cs)
- [Engine/HistoricalData/BrokerageHistoryProvider.cs](Engine/HistoricalData/BrokerageHistoryProvider.cs)
- [Engine/HistoricalData/SineHistoryProvider.cs](Engine/HistoricalData/SineHistoryProvider.cs)
- [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs](Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs)
- [Engine/HistoricalData/SynchronizingHistoryProvider.cs](Engine/HistoricalData/SynchronizingHistoryProvider.cs)
- [Tests/Algorithm/AlgorithmAddDataTests.cs](Tests/Algorithm/AlgorithmAddDataTests.cs)
- [Tests/Algorithm/AlgorithmHistoryTests.cs](Tests/Algorithm/AlgorithmHistoryTests.cs)
- [Tests/Common/Util/ExtensionsTests.cs](Tests/Common/Util/ExtensionsTests.cs)
- [Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs](Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs)

</details>



## Purpose and Scope

This document explains the historical data access system in the LEAN Engine. It covers how algorithms retrieve past market data via `History()` methods in `QCAlgorithm`, the underlying `IHistoryProvider` architecture (`SubscriptionDataReaderHistoryProvider`, `BrokerageHistoryProvider`), indicator warmup mechanics, algorithm warmup configuration (`SetWarmup()`), and request patterns across various asset classes, resolutions, and data types.

For real-time data ingestion, refer to [Data Feed Architecture](#4.1). For dynamic security selection, refer to [Universe Selection](#4.3).

Sources: [Algorithm/QCAlgorithm.History.cs:44-50](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:37-38]()

## Architecture Overview

The historical data access pipeline connects algorithm requests to underlying data providers through request factories, history providers, and enumerator pipelines.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Algorithm Layer"
        QCAlgorithm["QCAlgorithm"]
        HistoryMethods["History() Method Overloads"]
        WarmupMethods["SetWarmup() / SetWarmUp()"]
    end
    
    subgraph "Request Processing"
        HistoryRequest["HistoryRequest"]
        CreateBarCountRequests["HistoryRequestFactory"]
    end
    
    subgraph "Data Provider Layer"
        IHistoryProvider["IHistoryProvider"]
        SubDataReaderHP["SubscriptionDataReaderHistoryProvider"]
        BrokerageHP["BrokerageHistoryProvider"]
    end
    
    subgraph "Data Processing"
        DataNormalization["DataNormalizationMode"]
        DataMapping["DataMappingMode"] 
        FillForward["FillForwardResolution"]
        MarketHours["SecurityExchangeHours"]
    end
    
    subgraph "Output Data Types"
        Slice["Slice"]
        DataDictionary["DataDictionary<T>"]
        TradeBar["TradeBar"]
        QuoteBar["QuoteBar"]
        Tick["Tick"]
        BaseDataCollection["BaseDataCollection"]
    end
    
    QCAlgorithm --> HistoryMethods
    HistoryMethods --> HistoryRequest
    WarmupMethods --> HistoryRequest
    HistoryRequest --> IHistoryProvider
    IHistoryProvider --> SubDataReaderHP
    IHistoryProvider --> BrokerageHP
    
    HistoryRequest --> DataNormalization
    HistoryRequest --> DataMapping
    HistoryRequest --> FillForward
    HistoryRequest --> MarketHours
    
    IHistoryProvider --> Slice
    IHistoryProvider --> DataDictionary
    IHistoryProvider --> TradeBar
    IHistoryProvider --> QuoteBar
    IHistoryProvider --> Tick
    IHistoryProvider --> BaseDataCollection
```

Sources: [Algorithm/QCAlgorithm.History.cs:44-49](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:37-38]()

## History Request Flow

When an algorithm invokes a `History()` method, LEAN constructs `HistoryRequest` objects and passes them to the active `IHistoryProvider`. The `SubscriptionDataReaderHistoryProvider` creates individual `SubscriptionDataReader` instances to parse data files from disk, applies corporate actions, and synchronizes streams into `Slice` collections.

```mermaid
sequenceDiagram
    participant Algorithm as "QCAlgorithm"
    participant HP as "SubscriptionDataReaderHistoryProvider"
    participant SDR as "SubscriptionDataReader"
    participant CEF as "CorporateEventEnumeratorFactory"
    
    Algorithm->>HP: "GetHistory(requests, sliceTimeZone)"
    HP->>HP: "CreateSubscription(request)"
    HP->>SDR: "new SubscriptionDataReader(config, request, ...)"
    SDR->>SDR: "Initialize()"
    HP->>CEF: "CreateEnumerators(reader, config, ...)"
    CEF-->>HP: "IEnumerator<BaseData>"
    HP->>HP: "CreateSliceEnumerableFromSubscriptions(subscriptions, ...)"
    HP-->>Algorithm: "IEnumerable<Slice>"
```

Sources: [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:87-98](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:103-165](), [Engine/DataFeeds/SubscriptionDataReader.cs:142-165]()

## History Method Overloads

The `QCAlgorithm` base class exposes multiple overloaded `History()` methods supporting time spans, explicit date ranges, bar counts, single symbols, collections of symbols, and generic custom data types.

### Time-Based History Requests

| Method Signature | Return Type | Description |
|------------------|-------------|-------------|
| `History(TimeSpan span)` | `IEnumerable<Slice>` | All configured securities over the specified timespan |
| `History(DateTime start, DateTime end)` | `IEnumerable<Slice>` | All configured securities between start and end dates |
| `History<T>(Symbol symbol, TimeSpan span)` | `IEnumerable<T>` | Single symbol, specific data type over timespan |
| `History<T>(IEnumerable<Symbol> symbols, DateTime start, DateTime end)` | `IEnumerable<DataDictionary<T>>` | Multiple symbols with typed data over a date range |

### Bar Count-Based History Requests

| Method Signature | Return Type | Description |
|------------------|-------------|-------------|
| `History(int periods)` | `IEnumerable<Slice>` | All configured securities for N prior bars |
| `History<T>(Symbol symbol, int periods)` | `IEnumerable<T>` | Single symbol, N bars of type T |
| `History<T>(IEnumerable<Symbol> symbols, int periods)` | `IEnumerable<DataDictionary<T>>` | Multiple symbols, N bars each |

Sources: [Algorithm/QCAlgorithm.History.cs:34-50](), [Algorithm/QCAlgorithm.History.cs:150-200]()

## Warmup Functionality

Algorithm warmup enables pre-loading of historical data prior to `Initialize()` completion, populating rolling windows, indicators, and portfolio states.

### Warmup Configuration Methods

| Method | Parameter Type | Description |
|--------|----------------|-------------|
| `SetWarmup(TimeSpan timeSpan)` | `TimeSpan` | Warm up by calendar duration |
| `SetWarmup(int barCount)` | `int` | Warm up by number of bars based on smallest resolution |
| `SetWarmup(TimeSpan timeSpan, Resolution resolution)` | `TimeSpan`, `Resolution` | Warm up with explicit resolution |
| `SetWarmup(int barCount, Resolution resolution)` | `int`, `Resolution` | Warm up bar count with explicit resolution |

### Warmup State Management

The algorithm state is tracked via `IsWarmingUp`. During warmup, `FileSystemDataFeed` configures subscription requests with `isWarmUp: true`, fetching historical slices until the algorithm start date is reached, at which point `SetFinishedWarmingUp()` is invoked.

```mermaid
graph TD
    subgraph "Warmup Initialization"
        SetWarmup["QCAlgorithm.SetWarmup()"]
        IsWarmingUpTrue["IsWarmingUp = true"]
    end
    
    subgraph "Data Feed Processing"
        FSD["FileSystemDataFeed.CreateSubscription()"]
        PivotTime["Calculate pivotTimeUtc"]
        WarmupReq["Create SubscriptionRequest (isWarmUp: true)"]
        WarmupEnum["CreateEnumerator(warmupRequest)"]
    end
    
    subgraph "Warmup Completion"
        Finished["QCAlgorithm.SetFinishedWarmingUp()"]
        IsWarmingUpFalse["IsWarmingUp = false"]
    end
    
    SetWarmup --> IsWarmingUpTrue
    IsWarmingUpTrue --> FSD
    FSD --> PivotTime
    PivotTime --> WarmupReq
    WarmupReq --> WarmupEnum
    WarmupEnum --> Finished
    Finished --> IsWarmingUpFalse
```

Sources: [Algorithm/QCAlgorithm.History.cs:67-161](), [Engine/DataFeeds/FileSystemDataFeed.cs:115-143]()

## Indicator Warmup and History

Indicators registered with securities or explicitly updated via algorithm events receive historical updates during the warmup phase. When `SetWarmup()` is active, data points streamed through the history enumerators update indicator states automatically.

Sources: [Algorithm/QCAlgorithm.History.cs:51-161](), [Engine/DataFeeds/FileSystemDataFeed.cs:115-143]()

## Resolution and Data Type Handling

Historical data feeds normalize and structure raw storage files via a modular enumerator pipeline.

### SubscriptionDataReader and Enumerators

The `SubscriptionDataReader` processes raw files and wraps output data through sanitization and transformation layers:
- **Corporate Events**: `CorporateEventEnumeratorFactory` applies stock splits and dividend adjustments.
- **Strict Daily Times**: `StrictDailyEndTimesEnumerator` aligns daily bars to exact exchange closing times.
- **Fill Forward**: `FillForwardEnumerator` (managed via `SynchronizingHistoryProvider`) fills missing periods according to requested fill-forward rules.

```mermaid
graph LR
    subgraph "Enumerator Pipeline"
        SDR["SubscriptionDataReader"]
        CEE["CorporateEventEnumerator"]
        SDE["StrictDailyEndTimesEnumerator"]
        FFE["FillForwardEnumerator"]
    end
    
    SDR --> CEE
    CEE --> SDE
    SDE --> FFE
    FFE --> Slice["Final Slice"]
```

Sources: [Engine/DataFeeds/SubscriptionDataReader.cs:39-165](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:134-165]()

## Universe History Requests

Historical constituents of dynamic universes can be queried using universe history overloads, returning collections of universe data across past time steps.

| Method | Description |
|--------|-------------|
| `History(Universe universe, int periods)` | Returns universe constituents for N periods |
| `History(Universe universe, TimeSpan span)` | Returns universe constituents over a time span |

Sources: [Engine/DataFeeds/UniverseSelection.cs:115-140](), [Algorithm/QCAlgorithm.Universe.cs:45-65]()

## Implementation Details: Live vs. FileSystem

- **`FileSystemDataFeed`**: Used in backtesting and warmup phases. It instantiates file-based subscription enumerators reading from local disk storage with zero network overhead.
- **`LiveTradingDataFeed`**: Used during live deployments. It inherits from `FileSystemDataFeed` to execute historical warmup requests via local disk or remote historical providers before transitioning to live data queue streams.

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-41](), [Engine/DataFeeds/LiveTradingDataFeed.cs:41-42](), [Engine/DataFeeds/LiveTradingDataFeed.cs:117-136]()

---

# Page: Example and Template Algorithms

# Example and Template Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/AddRemoveSecurityRegressionAlgorithm.cs](Algorithm.CSharp/AddRemoveSecurityRegressionAlgorithm.cs)
- [Algorithm.CSharp/Alphas/GlobalEquityMeanReversionIBSAlpha.cs](Algorithm.CSharp/Alphas/GlobalEquityMeanReversionIBSAlpha.cs)
- [Algorithm.CSharp/Alphas/GreenblattMagicFormulaAlpha.cs](Algorithm.CSharp/Alphas/GreenblattMagicFormulaAlpha.cs)
- [Algorithm.CSharp/Alphas/IntradayReversalCurrencyMarketsAlpha.cs](Algorithm.CSharp/Alphas/IntradayReversalCurrencyMarketsAlpha.cs)
- [Algorithm.CSharp/Alphas/MeanReversionLunchBreakAlpha.cs](Algorithm.CSharp/Alphas/MeanReversionLunchBreakAlpha.cs)
- [Algorithm.CSharp/Alphas/RebalancingLeveragedETFAlpha.cs](Algorithm.CSharp/Alphas/RebalancingLeveragedETFAlpha.cs)
- [Algorithm.CSharp/Alphas/SykesShortMicroCapAlpha.cs](Algorithm.CSharp/Alphas/SykesShortMicroCapAlpha.cs)
- [Algorithm.CSharp/Alphas/TripleLeveragedETFPairVolatilityDecayAlpha.cs](Algorithm.CSharp/Alphas/TripleLeveragedETFPairVolatilityDecayAlpha.cs)
- [Algorithm.CSharp/AutoRegressiveIntegratedMovingAverageRegressionAlgorithm.cs](Algorithm.CSharp/AutoRegressiveIntegratedMovingAverageRegressionAlgorithm.cs)
- [Algorithm.CSharp/AutomaticIndicatorWarmupRegressionAlgorithm.cs](Algorithm.CSharp/AutomaticIndicatorWarmupRegressionAlgorithm.cs)
- [Algorithm.CSharp/BasicSetAccountCurrencyAlgorithm.cs](Algorithm.CSharp/BasicSetAccountCurrencyAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateAlgorithm.cs](Algorithm.CSharp/BasicTemplateAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateCryptoAlgorithm.cs](Algorithm.CSharp/BasicTemplateCryptoAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateDailyAlgorithm.cs](Algorithm.CSharp/BasicTemplateDailyAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateIntrinioEconomicData.cs](Algorithm.CSharp/BasicTemplateIntrinioEconomicData.cs)
- [Algorithm.CSharp/BasicTemplateMultiAssetAlgorithm.cs](Algorithm.CSharp/BasicTemplateMultiAssetAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateOptionTradesAlgorithm.cs](Algorithm.CSharp/BasicTemplateOptionTradesAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateOptionsConsolidationAlgorithm.cs](Algorithm.CSharp/BasicTemplateOptionsConsolidationAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateOptionsHistoryAlgorithm.cs](Algorithm.CSharp/BasicTemplateOptionsHistoryAlgorithm.cs)
- [Algorithm.CSharp/BrokerageActivityEventHandlingAlgorithm.cs](Algorithm.CSharp/BrokerageActivityEventHandlingAlgorithm.cs)
- [Algorithm.CSharp/BubbleAlgorithm.cs](Algorithm.CSharp/BubbleAlgorithm.cs)
- [Algorithm.CSharp/CancelOpenOrdersRegressionAlgorithm.cs](Algorithm.CSharp/CancelOpenOrdersRegressionAlgorithm.cs)
- [Algorithm.CSharp/ConvertToFrameworkAlgorithm.cs](Algorithm.CSharp/ConvertToFrameworkAlgorithm.cs)
- [Algorithm.CSharp/CustomBenchmarkAlgorithm.cs](Algorithm.CSharp/CustomBenchmarkAlgorithm.cs)
- [Algorithm.CSharp/CustomChartingAlgorithm.cs](Algorithm.CSharp/CustomChartingAlgorithm.cs)
- [Algorithm.CSharp/CustomDataBitcoinAlgorithm.cs](Algorithm.CSharp/CustomDataBitcoinAlgorithm.cs)
- [Algorithm.CSharp/CustomDataMultiFileObjectStoreRegressionAlgorithm.cs](Algorithm.CSharp/CustomDataMultiFileObjectStoreRegressionAlgorithm.cs)
- [Algorithm.CSharp/CustomDataNIFTYAlgorithm.cs](Algorithm.CSharp/CustomDataNIFTYAlgorithm.cs)
- [Algorithm.CSharp/CustomDataObjectStoreRegressionAlgorithm.cs](Algorithm.CSharp/CustomDataObjectStoreRegressionAlgorithm.cs)
- [Algorithm.CSharp/CustomDataRegressionAlgorithm.cs](Algorithm.CSharp/CustomDataRegressionAlgorithm.cs)
- [Algorithm.CSharp/CustomDataUniverseRegressionAlgorithm.cs](Algorithm.CSharp/CustomDataUniverseRegressionAlgorithm.cs)
- [Algorithm.CSharp/CustomModelsAlgorithm.cs](Algorithm.CSharp/CustomModelsAlgorithm.cs)
- [Algorithm.CSharp/CustomUniverseWithBenchmarkRegressionAlgorithm.cs](Algorithm.CSharp/CustomUniverseWithBenchmarkRegressionAlgorithm.cs)
- [Algorithm.CSharp/DailyHistoryForMinuteResolutionRegressionAlgorithm.cs](Algorithm.CSharp/DailyHistoryForMinuteResolutionRegressionAlgorithm.cs)
- [Algorithm.CSharp/DailyResolutionSplitRegressionAlgorithm.cs](Algorithm.CSharp/DailyResolutionSplitRegressionAlgorithm.cs)
- [Algorithm.CSharp/DisplacedMovingAverageRibbon.cs](Algorithm.CSharp/DisplacedMovingAverageRibbon.cs)
- [Algorithm.CSharp/DropboxBaseDataUniverseSelectionAlgorithm.cs](Algorithm.CSharp/DropboxBaseDataUniverseSelectionAlgorithm.cs)
- [Algorithm.CSharp/DropboxUniverseSelectionAlgorithm.cs](Algorithm.CSharp/DropboxUniverseSelectionAlgorithm.cs)
- [Algorithm.CSharp/DuplicateSecurityWithBenchmarkRegressionAlgorithm.cs](Algorithm.CSharp/DuplicateSecurityWithBenchmarkRegressionAlgorithm.cs)
- [Algorithm.CSharp/EmitInsightCryptoCashAccountType.cs](Algorithm.CSharp/EmitInsightCryptoCashAccountType.cs)
- [Algorithm.CSharp/FeeModelNotUsingAccountCurrency.cs](Algorithm.CSharp/FeeModelNotUsingAccountCurrency.cs)
- [Algorithm.CSharp/ForexInternalFeedOnDataHigherResolutionRegressionAlgorithm.cs](Algorithm.CSharp/ForexInternalFeedOnDataHigherResolutionRegressionAlgorithm.cs)
- [Algorithm.CSharp/ForexInternalFeedOnDataSameResolutionRegressionAlgorithm.cs](Algorithm.CSharp/ForexInternalFeedOnDataSameResolutionRegressionAlgorithm.cs)
- [Algorithm.CSharp/FreePortfolioValueRegressionAlgorithm.cs](Algorithm.CSharp/FreePortfolioValueRegressionAlgorithm.cs)
- [Algorithm.CSharp/IndicatorSuiteAlgorithm.cs](Algorithm.CSharp/IndicatorSuiteAlgorithm.cs)
- [Algorithm.CSharp/LiveFeaturesAlgorithm.cs](Algorithm.CSharp/LiveFeaturesAlgorithm.cs)
- [Algorithm.CSharp/MACDTrendAlgorithm.cs](Algorithm.CSharp/MACDTrendAlgorithm.cs)
- [Algorithm.CSharp/MarginRemainingRegressionAlgorithm.cs](Algorithm.CSharp/MarginRemainingRegressionAlgorithm.cs)
- [Algorithm.CSharp/OrderSubmissionDataRegressionAlgorithm.cs](Algorithm.CSharp/OrderSubmissionDataRegressionAlgorithm.cs)
- [Algorithm.CSharp/ScheduledEventsAlgorithm.cs](Algorithm.CSharp/ScheduledEventsAlgorithm.cs)
- [Algorithm.CSharp/SetAccountCurrencyCashBuyingPowerModelRegressionAlgorithm.cs](Algorithm.CSharp/SetAccountCurrencyCashBuyingPowerModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/SetAccountCurrencySecurityMarginModelRegressionAlgorithm.cs](Algorithm.CSharp/SetAccountCurrencySecurityMarginModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/SmaCrossUniverseSelectionAlgorithm.cs](Algorithm.CSharp/SmaCrossUniverseSelectionAlgorithm.cs)
- [Algorithm.CSharp/StartingCapitalRegressionAlgorithm.cs](Algorithm.CSharp/StartingCapitalRegressionAlgorithm.cs)
- [Algorithm.CSharp/UniverseSharingSecurityDifferentSubscriptionRequestRegressionAlgorithm.cs](Algorithm.CSharp/UniverseSharingSecurityDifferentSubscriptionRequestRegressionAlgorithm.cs)
- [Algorithm.CSharp/UniverseSharingSubscriptionTradableRegressionAlgorithm.cs](Algorithm.CSharp/UniverseSharingSubscriptionTradableRegressionAlgorithm.cs)
- [Algorithm.CSharp/WarmupConversionRatesRegressionAlgorithm.cs](Algorithm.CSharp/WarmupConversionRatesRegressionAlgorithm.cs)
- [Algorithm.Python/Alphas/ContingentClaimsAnalysisDefaultPredictionAlpha.py](Algorithm.Python/Alphas/ContingentClaimsAnalysisDefaultPredictionAlpha.py)
- [Algorithm.Python/Alphas/GlobalEquityMeanReversionIBSAlpha.py](Algorithm.Python/Alphas/GlobalEquityMeanReversionIBSAlpha.py)
- [Algorithm.Python/Alphas/GreenblattMagicFormulaAlpha.py](Algorithm.Python/Alphas/GreenblattMagicFormulaAlpha.py)
- [Algorithm.Python/Alphas/IntradayReversalCurrencyMarketsAlpha.py](Algorithm.Python/Alphas/IntradayReversalCurrencyMarketsAlpha.py)
- [Algorithm.Python/Alphas/MeanReversionLunchBreakAlpha.py](Algorithm.Python/Alphas/MeanReversionLunchBreakAlpha.py)
- [Algorithm.Python/Alphas/PriceGapMeanReversionAlpha.py](Algorithm.Python/Alphas/PriceGapMeanReversionAlpha.py)
- [Algorithm.Python/Alphas/RebalancingLeveragedETFAlpha.py](Algorithm.Python/Alphas/RebalancingLeveragedETFAlpha.py)
- [Algorithm.Python/Alphas/SykesShortMicroCapAlpha.py](Algorithm.Python/Alphas/SykesShortMicroCapAlpha.py)
- [Algorithm.Python/Alphas/TriangleExchangeRateArbitrageAlpha.py](Algorithm.Python/Alphas/TriangleExchangeRateArbitrageAlpha.py)
- [Algorithm.Python/Alphas/TripleLeverageETFPairVolatilityDecayAlpha.py](Algorithm.Python/Alphas/TripleLeverageETFPairVolatilityDecayAlpha.py)
- [Algorithm.Python/AutoRegressiveIntegratedMovingAverageRegressionAlgorithm.py](Algorithm.Python/AutoRegressiveIntegratedMovingAverageRegressionAlgorithm.py)
- [Algorithm.Python/BasicTemplateCryptoAlgorithm.py](Algorithm.Python/BasicTemplateCryptoAlgorithm.py)
- [Algorithm.Python/BasicTemplateFuturesAlgorithm.py](Algorithm.Python/BasicTemplateFuturesAlgorithm.py)
- [Algorithm.Python/BasicTemplateFuturesConsolidationAlgorithm.py](Algorithm.Python/BasicTemplateFuturesConsolidationAlgorithm.py)
- [Algorithm.Python/BasicTemplateIntrinioEconomicData.py](Algorithm.Python/BasicTemplateIntrinioEconomicData.py)
- [Algorithm.Python/BasicTemplateOptionStrategyAlgorithm.py](Algorithm.Python/BasicTemplateOptionStrategyAlgorithm.py)
- [Algorithm.Python/BasicTemplateOptionTradesAlgorithm.py](Algorithm.Python/BasicTemplateOptionTradesAlgorithm.py)
- [Algorithm.Python/BasicTemplateOptionsAlgorithm.py](Algorithm.Python/BasicTemplateOptionsAlgorithm.py)
- [Algorithm.Python/BasicTemplateOptionsConsolidationAlgorithm.py](Algorithm.Python/BasicTemplateOptionsConsolidationAlgorithm.py)
- [Algorithm.Python/BasicTemplateOptionsFilterUniverseAlgorithm.py](Algorithm.Python/BasicTemplateOptionsFilterUniverseAlgorithm.py)
- [Algorithm.Python/BasicTemplateOptionsHistoryAlgorithm.py](Algorithm.Python/BasicTemplateOptionsHistoryAlgorithm.py)
- [Algorithm.Python/BrokerageActivityEventHandlingAlgorithm.py](Algorithm.Python/BrokerageActivityEventHandlingAlgorithm.py)
- [Algorithm.Python/BrokerageModelAlgorithm.py](Algorithm.Python/BrokerageModelAlgorithm.py)
- [Algorithm.Python/BubbleAlgorithm.py](Algorithm.Python/BubbleAlgorithm.py)
- [Algorithm.Python/CoarseFineFundamentalComboAlgorithm.py](Algorithm.Python/CoarseFineFundamentalComboAlgorithm.py)
- [Algorithm.Python/CoarseFineFundamentalRegressionAlgorithm.py](Algorithm.Python/CoarseFineFundamentalRegressionAlgorithm.py)
- [Algorithm.Python/CustomBenchmarkAlgorithm.py](Algorithm.Python/CustomBenchmarkAlgorithm.py)
- [Algorithm.Python/CustomChartingAlgorithm.py](Algorithm.Python/CustomChartingAlgorithm.py)
- [Algorithm.Python/CustomDataBitcoinAlgorithm.py](Algorithm.Python/CustomDataBitcoinAlgorithm.py)
- [Algorithm.Python/CustomDataMultiFileObjectStoreRegressionAlgorithm.py](Algorithm.Python/CustomDataMultiFileObjectStoreRegressionAlgorithm.py)
- [Algorithm.Python/CustomDataNIFTYAlgorithm.py](Algorithm.Python/CustomDataNIFTYAlgorithm.py)
- [Algorithm.Python/CustomDataRegressionAlgorithm.py](Algorithm.Python/CustomDataRegressionAlgorithm.py)
- [Algorithm.Python/CustomModelsAlgorithm.py](Algorithm.Python/CustomModelsAlgorithm.py)
- [Algorithm.Python/CustomOptionExerciseModelRegressionAlgorithm.py](Algorithm.Python/CustomOptionExerciseModelRegressionAlgorithm.py)
- [Algorithm.Python/DailyAlgorithm.py](Algorithm.Python/DailyAlgorithm.py)
- [Algorithm.Python/DelistingEventsAlgorithm.py](Algorithm.Python/DelistingEventsAlgorithm.py)
- [Algorithm.Python/DisplacedMovingAverageRibbon.py](Algorithm.Python/DisplacedMovingAverageRibbon.py)
- [Algorithm.Python/DividendAlgorithm.py](Algorithm.Python/DividendAlgorithm.py)
- [Algorithm.Python/DropboxBaseDataUniverseSelectionAlgorithm.py](Algorithm.Python/DropboxBaseDataUniverseSelectionAlgorithm.py)
- [Algorithm.Python/DropboxUniverseSelectionAlgorithm.py](Algorithm.Python/DropboxUniverseSelectionAlgorithm.py)
- [Algorithm.Python/ETFGlobalRotationAlgorithm.py](Algorithm.Python/ETFGlobalRotationAlgorithm.py)
- [Algorithm.Python/EmaCrossUniverseSelectionAlgorithm.py](Algorithm.Python/EmaCrossUniverseSelectionAlgorithm.py)
- [Algorithm.Python/FundamentalUniverseSelectionRegressionAlgorithm.py](Algorithm.Python/FundamentalUniverseSelectionRegressionAlgorithm.py)
- [Algorithm.Python/IndicatorSuiteAlgorithm.py](Algorithm.Python/IndicatorSuiteAlgorithm.py)
- [Algorithm.Python/LimitFillRegressionAlgorithm.py](Algorithm.Python/LimitFillRegressionAlgorithm.py)
- [Algorithm.Python/LiveFeaturesAlgorithm.py](Algorithm.Python/LiveFeaturesAlgorithm.py)
- [Algorithm.Python/MACDTrendAlgorithm.py](Algorithm.Python/MACDTrendAlgorithm.py)
- [Algorithm.Python/MarketOnOpenOnCloseAlgorithm.py](Algorithm.Python/MarketOnOpenOnCloseAlgorithm.py)
- [Algorithm.Python/RegressionAlgorithm.py](Algorithm.Python/RegressionAlgorithm.py)
- [Algorithm.Python/RegressionChannelAlgorithm.py](Algorithm.Python/RegressionChannelAlgorithm.py)
- [Algorithm.Python/ScheduledEventsAlgorithm.py](Algorithm.Python/ScheduledEventsAlgorithm.py)
- [Algorithm.Python/SmaCrossUniverseSelectionAlgorithm.py](Algorithm.Python/SmaCrossUniverseSelectionAlgorithm.py)
- [Algorithm.Python/UniverseSelectionDefinitionsAlgorithm.py](Algorithm.Python/UniverseSelectionDefinitionsAlgorithm.py)
- [Algorithm.Python/UniverseSelectionRegressionAlgorithm.py](Algorithm.Python/UniverseSelectionRegressionAlgorithm.py)
- [Algorithm.Python/UpdateOrderRegressionAlgorithm.py](Algorithm.Python/UpdateOrderRegressionAlgorithm.py)
- [Algorithm.Python/UserDefinedUniverseAlgorithm.py](Algorithm.Python/UserDefinedUniverseAlgorithm.py)
- [Common/Data/Custom/Intrinio/EconomicDataSources.cs](Common/Data/Custom/Intrinio/EconomicDataSources.cs)
- [Common/Data/Custom/Intrinio/IntrinioConfig.cs](Common/Data/Custom/Intrinio/IntrinioConfig.cs)
- [Common/Data/Custom/Intrinio/IntrinioEconomicData.cs](Common/Data/Custom/Intrinio/IntrinioEconomicData.cs)
- [Engine/DataFeeds/Enumerators/Factories/TimeTriggeredUniverseSubscriptionEnumeratorFactory.cs](Engine/DataFeeds/Enumerators/Factories/TimeTriggeredUniverseSubscriptionEnumeratorFactory.cs)
- [Engine/DataFeeds/FillForwardResolutionChangedEvent.cs](Engine/DataFeeds/FillForwardResolutionChangedEvent.cs)
- [Engine/DataFeeds/SubscriptionFrontierTimeProvider.cs](Engine/DataFeeds/SubscriptionFrontierTimeProvider.cs)

</details>



## Purpose and Scope
The LEAN Algorithmic Trading Engine provides extensive libraries of example and template algorithms in both C# (`Algorithm.CSharp`) and Python (`Algorithm.Python`). These libraries serve a dual purpose: they act as onboarding blueprints and reference implementations for users developing trading strategies across various asset classes (Equities, Options, Futures, Crypto, and Custom Data), and they form the core of LEAN's automated regression testing infrastructure via the `IRegressionAlgorithmDefinition` interface. 

This section surveys the architecture, organization, and implementation patterns found across LEAN's template libraries, detailing how strategies interact with the core `QCAlgorithm` base class, data subscriptions, custom feeds, universe selection, and live trading notification handlers.

---

## 2.7.1 Overview of Algorithm Libraries (`Algorithm.CSharp` & `Algorithm.Python`)

LEAN organizes user-facing algorithms into two primary assemblies/directories corresponding to the supported execution languages:
- **`QuantConnect.Algorithm.CSharp`**: Contains native C# algorithm classes inheriting directly from `QCAlgorithm` and frequently implementing `IRegressionAlgorithmDefinition` to validate engine outputs against regression criteria [Algorithm.CSharp/BasicTemplateAlgorithm.cs:29-30]().
- **`QuantConnect.Algorithm.Python`**: Contains Python implementations that interoperate with LEAN via Python.NET, utilizing wrapper modules like `AlgorithmImports.py` to import core .NET types.

### Regression Metadata Structure
Algorithms designed as regression tests define expected performance statistics, data point counts, and execution status so that continuous integration pipelines can assert functional correctness.

```mermaid
graph TD
  QCAlgorithm["QCAlgorithm Base Class"] --> CSharpAlgo["Algorithm.CSharp Template Classes"]
  QCAlgorithm --> PythonAlgo["Algorithm.Python Template Classes"]
  CSharpAlgo --> RegDef["IRegressionAlgorithmDefinition Interface"]
  RegDef --> Stats["ExpectedStatistics Dictionary"]
  RegDef --> DataPoints["DataPoints / HistoryPoints Count"]
  RegDef --> Status["AlgorithmStatus Validation"]

  style QCAlgorithm fill:none,stroke:#000,stroke-width:1px
  style CSharpAlgo fill:none,stroke:#000,stroke-width:1px
  style PythonAlgo fill:none,stroke:#000,stroke-width:1px
  style RegDef fill:none,stroke:#000,stroke-width:1px
  style Stats fill:none,stroke:#000,stroke-width:1px
  style DataPoints fill:none,stroke:#000,stroke-width:1px
  style Status fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Architectural relationship between base algorithm classes and regression definition contracts.*

Sources: `Algorithm.CSharp/BasicTemplateAlgorithm.cs`

---

## 2.7.2 Asset Class Templates

The template libraries provide canonical implementations for each supported asset class, showcasing proper initialization, subscription parameters, and asset-specific order or pricing model configurations.

### Equity & Basic Template
The basic template initializes cash, date ranges, and equity subscriptions using `AddEquity` [Algorithm.CSharp/BasicTemplateAlgorithm.cs:36-50]().
- **File References**: `Algorithm.CSharp/BasicTemplateAlgorithm.cs`, `Algorithm.Python/BasicTemplateAlgorithm.py`.
- **Key Methods**: `Initialize()` sets up date bounds and cash limits; `OnData(Slice slice)` evaluates portfolio state and executes market orders (`SetHoldings`) [Algorithm.CSharp/BasicTemplateAlgorithm.cs:36-63]().

### Crypto Template
Crypto templates demonstrate multi-currency cash management (e.g., USD, EUR, BTC, ETH) and brokerage-specific rules such as `BrokerageName.GDAX` with `AccountType.Cash` [Algorithm.CSharp/BasicTemplateCryptoAlgorithm.cs:41-61]().
- **File References**: `Algorithm.CSharp/BasicTemplateCryptoAlgorithm.cs`, `Algorithm.Python/BasicTemplateCryptoAlgorithm.py`.
- **Key Functionality**: Inspects `Portfolio.CashBook` conversion rates [Algorithm.CSharp/BasicTemplateCryptoAlgorithm.cs:85-96](), utilizes limit orders, and handles reserved margin for open orders [Algorithm.CSharp/BasicTemplateCryptoAlgorithm.cs:115-120]().

### Futures Template
Futures templates demonstrate canonical subscription handling, expiry filtering via `SetFilter`, and security seeding [Algorithm.Python/BasicTemplateFuturesAlgorithm.py:26-47]().
- **File References**: `Algorithm.CSharp/BasicTemplateFuturesAlgorithm.cs`, `Algorithm.Python/BasicTemplateFuturesAlgorithm.py`.
- **Key Functionality**: Subscribes to index futures (`Futures.Indices.SP_500_E_MINI`), applies temporal filters [Algorithm.Python/BasicTemplateFuturesAlgorithm.py:34-41](), and validates margin models (`FutureMarginModel`) during algorithm termination [Algorithm.Python/BasicTemplateFuturesAlgorithm.py:61-72]().

### Options Template
Options templates showcase option chain filtering (`SetFilter`), volatility models, and Greek calculations [Algorithm.Python/BasicTemplateOptionsHistoryAlgorithm.py:26-46]().
- **File References**: `Algorithm.CSharp/BasicTemplateOptionsHistoryAlgorithm.cs`, `Algorithm.Python/BasicTemplateOptionsHistoryAlgorithm.py`.
- **Key Functionality**: Assigns `OptionPriceModels.black_scholes()`, warms up pricing models, and reads contract Greeks (`contract.greeks.delta`, `contract.implied_volatility`) in `OnData` [Algorithm.Python/BasicTemplateOptionsHistoryAlgorithm.py:41-67]().

Sources: `Algorithm.CSharp/BasicTemplateAlgorithm.cs`, `Algorithm.CSharp/BasicTemplateCryptoAlgorithm.cs`, `Algorithm.Python/BasicTemplateFuturesAlgorithm.py`, `Algorithm.Python/BasicTemplateOptionsHistoryAlgorithm.py`

---

## 2.7.3 Custom Data and External Source Integrations

LEAN supports importing arbitrary external data sources via the `BaseData` class hierarchy. Template algorithms such as `CustomDataRegressionAlgorithm` [Algorithm.CSharp/CustomDataRegressionAlgorithm.cs:34-35]() and `BasicTemplateIntrinioEconomicData` [Algorithm.CSharp/BasicTemplateIntrinioEconomicData.cs:32]() illustrate how to implement custom data types.

### Custom Data Pipeline Architecture

```mermaid
graph TD
  QCAlgorithm["QCAlgorithm.AddData<T>()"] --> SubManager["SubscriptionManager"]
  SubManager --> CustomDataClass["BaseData Derived Class (e.g. Bitcoin)"]
  CustomDataClass --> GetSource["GetSource(SubscriptionDataConfig, DateTime, bool)"]
  GetSource --> Transport["SubscriptionDataSource (REST / File / Zip)"]
  Transport --> Reader["Reader(SubscriptionDataConfig, string, DateTime, bool)"]
  Reader --> Slice["Data Pumped into OnData(Slice) / OnData(T)"]

  style QCAlgorithm fill:none,stroke:#000,stroke-width:1px
  style SubManager fill:none,stroke:#000,stroke-width:1px
  style CustomDataClass fill:none,stroke:#000,stroke-width:1px
  style GetSource fill:none,stroke:#000,stroke-width:1px
  style Transport fill:none,stroke:#000,stroke-width:1px
  style Reader fill:none,stroke:#000,stroke-width:1px
  style Slice fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data flow pipeline for custom data subscription, source resolution, and line parsing.*

### Implementation Details
1. **Source Definition**: The custom data type overrides `GetSource` to return a `SubscriptionDataSource` pointing to local files, FTP, or REST endpoints [Algorithm.Python/CustomDataRegressionAlgorithm.py:59-67]().
2. **Line Parsing**: The `Reader` method processes raw text lines (CSV/JSON) and maps them into strongly typed properties on the custom data object [Algorithm.Python/CustomDataRegressionAlgorithm.py:69-117]().
3. **Rate Limiting**: Algorithms like `BasicTemplateIntrinioEconomicData` incorporate rate-limiting structures (`IntrinioConfig.RateGate`) to respect third-party API throttling during backtesting and live execution [Common/Data/Custom/Intrinio/IntrinioEconomicData.cs:126-146]().

Sources: `Algorithm.CSharp/BasicTemplateIntrinioEconomicData.cs`, `Algorithm.Python/CustomDataRegressionAlgorithm.py`, `Common/Data/Custom/Intrinio/IntrinioEconomicData.cs`

---

## 2.7.4 Algorithm Framework and Universe Selection Templates

LEAN's modular Algorithm Framework decouples strategy logic into distinct components: Alpha Generation, Portfolio Construction, Execution, Risk Management, and Universe Selection. Templates demonstrate both programmatic custom universes and advanced factor-based framework models.

### Coarse and Fine Universe Selection
Algorithms like `EmaCrossUniverseSelectionAlgorithm` [Algorithm.Python/EmaCrossUniverseSelectionAlgorithm.py:24]() and `ContingentClaimsAnalysisDefaultPredictionAlpha` [Algorithm.Python/ContingentClaimsAnalysisDefaultPredictionAlpha.py:21]() implement dynamic universe selection:
- **Coarse Selection**: Filters broad equity universes (e.g., top symbols by dollar volume) using daily coarse data [Algorithm.Python/EmaCrossUniverseSelectionAlgorithm.py:45-66]().
- **Indicator State Tracking**: Utilizes helper classes (`SymbolData`) to maintain technical indicators (such as `ExponentialMovingAverage`) across universe constituents without explicit manual initialization in the main algorithm class [Algorithm.Python/EmaCrossUniverseSelectionAlgorithm.py:80-96]().
- **Fine Selection**: Accesses fundamental data statements (balance sheets, income statements) to evaluate financial health metrics [Algorithm.Python/ContingentClaimsAnalysisDefaultPredictionAlpha.py:89-108]().

Sources: `Algorithm.Python/EmaCrossUniverseSelectionAlgorithm.py`, `Algorithm.Python/Alphas/ContingentClaimsAnalysisDefaultPredictionAlpha.py`

---

## 2.7.5 Live Trading and Notification Templates

The `LiveTradingFeaturesAlgorithm` demonstrates production-ready patterns for live deployments, including external alerts, runtime statistics configuration, and brokerage event handling [Algorithm.CSharp/LiveFeaturesAlgorithm.cs:33-34]().

### Key Live Trading Callbacks
- **`OnBrokerageMessage(BrokerageMessageEvent messageEvent)`**: Captures connection warnings, margin alerts, or informational messages from the underlying brokerage [Algorithm.CSharp/LiveFeaturesAlgorithm.cs:103-106]().
- **`OnBrokerageDisconnect()` / `OnBrokerageReconnect()`**: Manages state flags when network connection to the brokerage is lost or restored [Algorithm.CSharp/LiveFeaturesAlgorithm.cs:109-124]().
- **Notification Pipeline**: Demonstrates multi-channel notifications via the `Notify` static class (Email, SMS, Webhook, Telegram, FTP, SFTP) [Algorithm.CSharp/LiveFeaturesAlgorithm.cs:86-95]().
- **Runtime Statistics**: Injects custom key-value pairs into LEAN's live status header using `SetRuntimeStatistic()` [Algorithm.CSharp/LiveFeaturesAlgorithm.cs:78]().

Sources: `Algorithm.CSharp/LiveFeaturesAlgorithm.cs`

---

# Page: Engine and Execution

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

# Page: Engine Architecture

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/Benchmarks/EmptySPXOptionChainBenchmark.cs](Algorithm.CSharp/Benchmarks/EmptySPXOptionChainBenchmark.cs)
- [Algorithm.CSharp/OptionAssignmentStatisticsRegressionAlgorithm.cs](Algorithm.CSharp/OptionAssignmentStatisticsRegressionAlgorithm.cs)
- [Algorithm.Python/Benchmarks/EmptySPXOptionChainBenchmark.py](Algorithm.Python/Benchmarks/EmptySPXOptionChainBenchmark.py)
- [Brokerages/DefaultConnectionHandler.cs](Brokerages/DefaultConnectionHandler.cs)
- [Brokerages/IConnectionHandler.cs](Brokerages/IConnectionHandler.cs)
- [Common/Brokerages/BrokerageName.cs](Common/Brokerages/BrokerageName.cs)
- [Common/Brokerages/IBrokerageModel.cs](Common/Brokerages/IBrokerageModel.cs)
- [Common/Interfaces/IJobQueueHandler.cs](Common/Interfaces/IJobQueueHandler.cs)
- [Common/Interfaces/IObjectStore.cs](Common/Interfaces/IObjectStore.cs)
- [Common/Isolator.cs](Common/Isolator.cs)
- [Common/IsolatorLimitResult.cs](Common/IsolatorLimitResult.cs)
- [Common/OS.cs](Common/OS.cs)
- [Common/Packets/AlgorithmNodePacket.cs](Common/Packets/AlgorithmNodePacket.cs)
- [Common/Packets/Controls.cs](Common/Packets/Controls.cs)
- [Common/Packets/LiveNodePacket.cs](Common/Packets/LiveNodePacket.cs)
- [Common/Packets/Packet.cs](Common/Packets/Packet.cs)
- [Common/Python/PythonInitializer.cs](Common/Python/PythonInitializer.cs)
- [Common/Storage/ObjectStore.cs](Common/Storage/ObjectStore.cs)
- [Common/Util/Composer.cs](Common/Util/Composer.cs)
- [Common/Util/WorkerThread.cs](Common/Util/WorkerThread.cs)
- [Engine/LeanEngineAlgorithmHandlers.cs](Engine/LeanEngineAlgorithmHandlers.cs)
- [Engine/LeanEngineSystemHandlers.cs](Engine/LeanEngineSystemHandlers.cs)
- [Engine/Storage/LocalObjectStore.cs](Engine/Storage/LocalObjectStore.cs)
- [Launcher/Program.cs](Launcher/Program.cs)
- [Launcher/QuantConnect.Lean.Launcher.csproj](Launcher/QuantConnect.Lean.Launcher.csproj)
- [Launcher/config.json](Launcher/config.json)
- [Queues/JobQueue.cs](Queues/JobQueue.cs)
- [Research/FutureHistory.cs](Research/FutureHistory.cs)
- [Research/OptionHistory.cs](Research/OptionHistory.cs)
- [Research/QuantBook.cs](Research/QuantBook.cs)
- [Tests/AlgorithmFactory/LoaderTests.cs](Tests/AlgorithmFactory/LoaderTests.cs)
- [Tests/Common/BrokerageNameTests.cs](Tests/Common/BrokerageNameTests.cs)
- [Tests/Common/IsolatorTests.cs](Tests/Common/IsolatorTests.cs)
- [Tests/Common/OSTests.cs](Tests/Common/OSTests.cs)
- [Tests/Common/Storage/LocalObjectStoreTests.cs](Tests/Common/Storage/LocalObjectStoreTests.cs)
- [Tests/Common/Util/ComposerTests.cs](Tests/Common/Util/ComposerTests.cs)
- [Tests/Research/QuantBookFundamentalTests.cs](Tests/Research/QuantBookFundamentalTests.cs)
- [Tests/Research/QuantBookHistoryTests.cs](Tests/Research/QuantBookHistoryTests.cs)
- [Tests/Research/QuantBookIndicatorsTests.cs](Tests/Research/QuantBookIndicatorsTests.cs)
- [Tests/Research/RegressionScripts/Test_QuantBookIndicator.py](Tests/Research/RegressionScripts/Test_QuantBookIndicator.py)

</details>



This document details the core orchestration architecture of the LEAN Algorithmic Trading Engine (`QuantConnect.Lean.Engine`), focusing on system and algorithm handlers, `Composer`-based dependency injection, process initialization via `Launcher/Program.cs`, resource isolation via `Isolator`, and the main execution lifecycle managed by `Engine.Run`.

For information about algorithm development and the `QCAlgorithm` base class, see the Core Algorithm Framework. For details about data feeds and processing, see the Data System. For brokerage integration specifics, see Brokerage Integration.

## Startup Orchestration and Component Initialization

The startup process begins in `QuantConnect.Lean.Launcher.Program.Main(string[] args)`, which coordinates configuration parsing, handler resolution, job queue polling, and engine invocation [Launcher/Program.cs:47-116](). 

```mermaid
graph TB
    subgraph "Launcher/Program.cs"
        Main["Program.Main()"] --> Parse["Config.MergeCommandLineArguments()"]
        Parse --> InitSys["Initializer.Start() &\nInitializer.GetSystemHandlers()"]
        InitSys --> NextJob["leanEngineSystemHandlers.JobQueue.NextJob()"]
        NextJob --> InitAlgo["Initializer.GetAlgorithmHandlers()"]
        InitAlgo --> PythonEnv["PythonInitializer.ActivatePythonVirtualEnvironment()"]
        PythonEnv --> LeanMgr["leanEngineSystemHandlers.LeanManager.Initialize()"]
        LeanMgr --> CreateEngine["new Engine.Engine()"]
        CreateEngine --> RunEngine["engine.Run(job, algorithmManager, ...)"]
    end

    subgraph "Engine Core"
        RunEngine --> EngineRun["Engine.Run()"]
    end

    Sources: [Launcher/Program.cs:47-109](), [Queues/JobQueue.cs:125-161]()
```

### Initialization Sequence
1. **Argument Parsing & Configuration**: `Program.Main` reads command-line arguments via `LeanArgumentParser.ParseArguments` and merges them into the global configuration via `Config.MergeCommandLineArgumentsWithConfiguration` [Launcher/Program.cs:57]().
2. **System Handlers Retrieval**: `Initializer.GetSystemHandlers()` instantiates core infrastructure handlers [Launcher/Program.cs:64]().
3. **Job Polling**: `leanEngineSystemHandlers.JobQueue.NextJob(out var assemblyPath)` retrieves the next `AlgorithmNodePacket` (such as a `BacktestNodePacket` or `LiveNodePacket`) from the job queue [Launcher/Program.cs:67](), along with the physical path to the compiled algorithm assembly (`.dll` or `.py`).
4. **Algorithm Handlers Retrieval**: `Initializer.GetAlgorithmHandlers()` configures algorithm-specific services like results handling, setup handling, transaction handling, and real-time monitoring [Launcher/Program.cs:69]().
5. **Environment Activation**: If specified in the job packet, `PythonInitializer.ActivatePythonVirtualEnvironment` initializes the target Python virtual environment [Launcher/Program.cs:78-79]().
6. **Engine Execution**: An instance of `Engine.Engine` is created and its `Run` method is invoked with the job packet and `AlgorithmManager` [Launcher/Program.cs:107-108]().

Sources: [Launcher/Program.cs:47-116](), [Queues/JobQueue.cs:125-161]()

## Composer-Based Dependency Injection

LEAN relies on a lightweight Managed Extensibility Framework (MEF) wrapper class named `Composer` (`QuantConnect.Util.Composer`) to discover, load, and instantiate component parts across assemblies [Common/Util/Composer.cs:35-60]().

### Assembly Discovery and MEF Container
The `Composer` constructor scans the base application directory, parent directories, and configured plugin directories for assemblies matching `QuantConnect.*.dll` and loads them safely into an internal `CompositionContainer` [Common/Util/Composer.cs:60-97]().

```mermaid
graph TD
    subgraph "QuantConnect.Util.Composer"
        ComposerCtor["Composer() Constructor"] --> FindDirs["Determine Primary DLL Lookup Directory & plugin-directory"]
        FindDirs --> Enumerate["Enumerate *.dll Files (QuantConnect.*.dll)"]
        Enumerate --> LoadParts["LoadPartsSafely() into CompositionContainer"]
        LoadParts --> ExportCache["Populate _exportedValues & _exportedTypes"]
    end

    subgraph "Consumption"
        ExportCache --> GetPart["composer.GetPart~T~()"]
        ExportCache --> GetExportedTypes["composer.GetExportedTypes~T~()"]
        ExportCache --> AddPart["composer.AddPart~T~(instance)"]
    end

    Sources: [Common/Util/Composer.cs:60-140]()
```

### Key Methods in `Composer`
- `GetPart<T>()` / `GetPart<T>(Func<T, bool> filter)`: Retrieves the first exported instance of type `T`, optionally filtered by a predicate [Common/Util/Composer.cs:146-156]().
- `GetExportedValues<T>()`: Returns all registered instances implementing contract type `T`.
- `AddPart<T>(T instance)`: Dynamically injects an instance into the composer export collection [Common/Util/Composer.cs:125-140]().

Sources: [Common/Util/Composer.cs:35-156]()

## System and Algorithm Handlers

LEAN segregates core engine dependencies into two primary container classes: `LeanEngineSystemHandlers` and `LeanEngineAlgorithmHandlers`. These are populated via configuration and dependency injection at startup.

### System Handlers (`LeanEngineSystemHandlers`)
Managed globally for the lifetime of the engine instance:
- **`JobQueue` (`IJobQueueHandler`)**: Fetches incoming deployment requests and queues execution jobs [Launcher/Program.cs:67]().
- **`Api` (`IApi`)**: Interacts with the QuantConnect REST API for reporting status, telemetry, and updates [Launcher/Program.cs:88]().
- **`Messaging` (`IMessagingHandler`)**: Publishes log messages, debugging output, and order events [Launcher/config.json:35-38]().
- **`LeanManager` (`ILeanManager`)**: Manages external command processing, live node maintenance, and synchronization [Launcher/Program.cs:103]().

### Algorithm Handlers (`LeanEngineAlgorithmHandlers`)
Scoped to the specific algorithm execution:
- **`Setup` (`ISetupHandler`)**: Initializes starting cash, dates, parameters, and strategy parameters.
- **`Results` (`IResultHandler`)**: Handles charting sampling, statistics generation, and result packaging.
- **`Transactions` (`ITransactionHandler`)**: Processes order requests, fill models, and transaction queues.
- **`RealTime` (`IRealTimeHandler`)**: Monitors real-time events, scheduled events, and timeouts.
- **`ObjectStore` (`IObjectStore`)**: Manages local or cloud persistent key-value storage for algorithms.

Sources: [Launcher/Program.cs:31-34](), [Launcher/config.json:35-44](), [Research/QuantBook.cs:125-156]()

## Resource Isolation via `Isolator`

The `Isolator` class (`QuantConnect.Isolator`) executes algorithm code blocks with strict limits on runtime duration and RAM consumption [Common/Isolator.cs:24-28](). It protects host nodes against infinite loops, runaway memory allocations, and memory leaks.

```mermaid
sequenceDiagram
    participant Launcher as "Program.Main"
    participant Isolator as "Isolator"
    participant Worker as "Task / WorkerThread"
    participant Monitor as "MonitorTask()"

    Launcher->>Isolator: ExecuteWithTimeLimit(timeSpan, withinCustomLimits, codeBlock, memoryCap)
    Isolator->>Worker: Start Task or dispatch to WorkerThread
    Isolator->>Monitor: MonitorTask(task, timeSpan, withinCustomLimits, memoryCap)
    
    loop Every sleepIntervalMillis (default 1000ms)
        Monitor->>Monitor: Sample GC.GetTotalMemory() & Compute EMA
        Monitor->>Monitor: Check custom limits (withinCustomLimits())
        alt Memory > memoryCap or Spike > 2x Cap or Timeout
            Monitor-->>Isolator: Return false (Limit exceeded)
            Isolator->>Worker: Cancel via CancellationTokenSource
        else Task completed successfully
            Monitor-->>Isolator: Return true
        end
    end

    Isolator-->>Launcher: Execution Result (bool)

    Sources: [Common/Isolator.cs:58-156]()
```

### Key Parameters and Limits (`Controls`)
Algorithm limits are defined via the `Controls` packet configuration [Common/Packets/Controls.cs:24-25](), which controls:
- **`RamAllocation`**: Maximum memory allocation cap in MB (default `1024` MB, or `int.MaxValue` in local CLI modes) [Common/Packets/Controls.cs:49](), [Queues/JobQueue.cs:145]().
- **`StorageLimit`**: Maximum byte size permitted in the `IObjectStore` (default `10737418240` bytes / 10 GB) [Common/Packets/Controls.cs:110](), [Common/Packets/Controls.cs:151]().
- **`StorageFileCount`**: Maximum file count permitted in the object store (default `10000`) [Common/Packets/Controls.cs:115](), [Common/Packets/Controls.cs:152]().

Sources: [Common/Isolator.cs:24-161](), [Common/Packets/Controls.cs:24-159]()

## Summary of Engine Architecture Components

| Component | Code Entity | Role & Responsibility |
|-----------|-------------|------------------------|
| Entry Point | `QuantConnect.Lean.Launcher.Program` | Bootstraps configuration, initializes logging, invokes engine [Launcher/Program.cs:28-116]() |
| Job Queue | `QuantConnect.Queues.JobQueue` | Fetches backtest or live deployment specifications (`AlgorithmNodePacket`) [Queues/JobQueue.cs:37-161]() |
| Dependency Injection | `QuantConnect.Util.Composer` | MEF container wrapper for discovering and loading LEAN plugins and handlers [Common/Util/Composer.cs:38-97]() |
| Resource Isolator | `QuantConnect.Isolator` | Monitors memory (EMA and spike limits) and execution time limits [Common/Isolator.cs:24-156]() |
| Limits Configuration | `QuantConnect.Packets.Controls` | Defines RAM allocations, symbol limits, and storage constraints [Common/Packets/Controls.cs:24-159]() |

Sources: [Launcher/Program.cs:28-116](), [Queues/JobQueue.cs:37-161](), [Common/Util/Composer.cs:38-97](), [Common/Isolator.cs:24-156](), [Common/Packets/Controls.cs:24-159]()

---

# Page: Algorithm Manager

# Algorithm Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/OnEndOfDayInternalSecurityRegressionAlgorithm.cs](Algorithm.CSharp/OnEndOfDayInternalSecurityRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionChainStrategyFiltersRegressionAlgorithm.cs](Algorithm.CSharp/OptionChainStrategyFiltersRegressionAlgorithm.cs)
- [Algorithm.CSharp/ScheduledEventsOrderRegressionAlgorithm.cs](Algorithm.CSharp/ScheduledEventsOrderRegressionAlgorithm.cs)
- [Algorithm.CSharp/UniverseSelectedRegressionAlgorithm.cs](Algorithm.CSharp/UniverseSelectedRegressionAlgorithm.cs)
- [Algorithm.Python/OptionChainStrategyFiltersRegressionAlgorithm.py](Algorithm.Python/OptionChainStrategyFiltersRegressionAlgorithm.py)
- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/Data/Market/BaseChain.cs](Common/Data/Market/BaseChain.cs)
- [Common/Data/Market/OptionChain.Filters.cs](Common/Data/Market/OptionChain.Filters.cs)
- [Common/Data/Market/OptionChain.cs](Common/Data/Market/OptionChain.cs)
- [Common/Data/Market/OptionContract.cs](Common/Data/Market/OptionContract.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Interfaces/IDataCacheProvider.cs](Common/Interfaces/IDataCacheProvider.cs)
- [Common/Interfaces/ISecurityPrice.cs](Common/Interfaces/ISecurityPrice.cs)
- [Common/IsolatorLimitResultProvider.cs](Common/IsolatorLimitResultProvider.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Scheduling/TimeConsumer.cs](Common/Scheduling/TimeConsumer.cs)
- [Common/Scheduling/TimeMonitor.cs](Common/Scheduling/TimeMonitor.cs)
- [Common/Securities/ContractSecurityFilterUniverse.cs](Common/Securities/ContractSecurityFilterUniverse.cs)
- [Common/Securities/EmptyContractFilter.cs](Common/Securities/EmptyContractFilter.cs)
- [Common/Securities/FuncSecurityDerivativeFilter.cs](Common/Securities/FuncSecurityDerivativeFilter.cs)
- [Common/Securities/Future/FutureFilterUniverse.cs](Common/Securities/Future/FutureFilterUniverse.cs)
- [Common/Securities/IDerivativeSecurityFilter.cs](Common/Securities/IDerivativeSecurityFilter.cs)
- [Common/Securities/IDerivativeSecurityFilterUniverse.cs](Common/Securities/IDerivativeSecurityFilterUniverse.cs)
- [Common/Securities/Option/IOptionContractFilters.cs](Common/Securities/Option/IOptionContractFilters.cs)
- [Common/Securities/Option/OptionChainFilterUniverse.cs](Common/Securities/Option/OptionChainFilterUniverse.cs)
- [Common/Securities/Option/OptionFilterUniverse.cs](Common/Securities/Option/OptionFilterUniverse.cs)
- [Common/Util/CashAmountUtil.cs](Common/Util/CashAmountUtil.cs)
- [Engine/AlgorithmManager.cs](Engine/AlgorithmManager.cs)
- [Engine/AlgorithmTimeLimitManager.cs](Engine/AlgorithmTimeLimitManager.cs)
- [Engine/DataFeeds/SingleEntryDataCacheProvider.cs](Engine/DataFeeds/SingleEntryDataCacheProvider.cs)
- [Engine/DataFeeds/TimeSlice.cs](Engine/DataFeeds/TimeSlice.cs)
- [Engine/DataFeeds/TimeSliceFactory.cs](Engine/DataFeeds/TimeSliceFactory.cs)
- [Engine/DataFeeds/ZipDataCacheProvider.cs](Engine/DataFeeds/ZipDataCacheProvider.cs)
- [Engine/Engine.cs](Engine/Engine.cs)
- [Engine/RealTime/BaseRealTimeHandler.cs](Engine/RealTime/BaseRealTimeHandler.cs)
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
- [Tests/Common/Data/Market/OptionChainTests.cs](Tests/Common/Data/Market/OptionChainTests.cs)
- [Tests/Common/IsolatorLimitResultProviderTests.cs](Tests/Common/IsolatorLimitResultProviderTests.cs)
- [Tests/Common/Securities/FutureFilterTests.cs](Tests/Common/Securities/FutureFilterTests.cs)
- [Tests/Common/Securities/OptionFilterTests.cs](Tests/Common/Securities/OptionFilterTests.cs)
- [Tests/Common/Securities/Options/OptionFilterUniverseTests.cs](Tests/Common/Securities/Options/OptionFilterUniverseTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/AlgorithmTimeLimitManagerTests.cs](Tests/Engine/AlgorithmTimeLimitManagerTests.cs)
- [Tests/Engine/DataCacheProviders/ZipDataCacheProviderTests.cs](Tests/Engine/DataCacheProviders/ZipDataCacheProviderTests.cs)
- [Tests/Engine/DataFeeds/TimeSliceTests.cs](Tests/Engine/DataFeeds/TimeSliceTests.cs)
- [Tests/Engine/RealTime/BacktestingRealTimeHandlerTests.cs](Tests/Engine/RealTime/BacktestingRealTimeHandlerTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)

</details>



The `AlgorithmManager` class executes the algorithm's time-step loop, processes market data, and coordinates user event handlers [Engine/AlgorithmManager.cs:44-48](). It serves as the core execution engine orchestrator between data feeds, transaction handlers, and user algorithms.

## Purpose and Scope

The `AlgorithmManager` manages the primary execution thread of a LEAN backtest or live trading session. Its responsibilities include:
- Executing the primary execution loop (`Run`) [Engine/AlgorithmManager.cs:121]()
- Processing `TimeSlice` objects provided by `ISynchronizer` [Engine/AlgorithmManager.cs:186]()
- Updating security prices, caching universe data, and scanning security models [Engine/AlgorithmManager.cs:244-283]()
- Managing corporate actions (splits, dividends, delistings) and symbol changes [Engine/AlgorithmManager.cs:290-340]()
- Monitoring and executing portfolio margin calls [Engine/AlgorithmManager.cs:344-395]()
- Invoking algorithm event handlers (`OnData`, `OnSplits`, `OnDividends`, `OnDelistings`, etc.) [Engine/AlgorithmManager.cs:400-582]()

Sources: [Engine/AlgorithmManager.cs:44-48]()

## Component Architecture and Initialization

The `AlgorithmManager` is instantiated by the engine framework and runs within the execution wrapper [Engine/Engine.cs:87-90](). It utilizes `AlgorithmTimeLimitManager` to track iteration runtimes and enforce token bucket limits [Engine/AlgorithmManager.cs:102-106]().

Title: Algorithm Manager Code-Space Component Architecture
```mermaid
graph TB
    EngineRun["Engine.Run()"] -->|Calls| AlgorithmManagerRun["AlgorithmManager.Run()"]
    ISynchronizer["ISynchronizer.StreamData()"] -->|Yields TimeSlice| AlgorithmManagerRun
    
    subgraph AlgorithmManager ["QuantConnect.Lean.Engine.AlgorithmManager"]
        AlgorithmManagerRun --> TimeLoop["Time-Step Execution Loop"]
        TimeLoop --> TimeLimit["AlgorithmTimeLimitManager"]
        TimeLoop --> PerfTool["PerformanceTrackingTool"]
    end
    
    AlgorithmManagerRun -->|Updates| IAlgorithm["IAlgorithm (QCAlgorithm)"]
    AlgorithmManagerRun -->|Triggers| ITransactionHandler["ITransactionHandler"]
    AlgorithmManagerRun -->|Samples| IResultHandler["IResultHandler"]
    
    Sources: [Engine/AlgorithmManager.cs:44-123](), [Engine/Engine.cs:87-122]()
```

Sources: [Engine/AlgorithmManager.cs:44-123](), [Engine/Engine.cs:87-122]()

### Initialization Sequence

The `Run` method initializes execution structures, reflection invokers for custom data subscriptions, and rate limiters [Engine/AlgorithmManager.cs:121-167]().

Title: AlgorithmManager Initialization Sequence
```mermaid
sequenceDiagram
    participant Engine as "Engine.Run()"
    participant AlgorithmManager as "AlgorithmManager.Run()"
    participant Algorithm as "IAlgorithm"
    participant Synchronizer as "ISynchronizer"
    
    Engine->>AlgorithmManager: "Run(job, algorithm, synchronizer, transactions, results, realtime, leanManager, tokenSource, perfTool)"
    activate AlgorithmManager
    AlgorithmManager->>AlgorithmManager: "Set _algorithm and _performanceTrackingTool"
    AlgorithmManager->>AlgorithmManager: "Configure TimeLimit.UserWarningHandler = results.DebugMessage"
    AlgorithmManager->>Algorithm: "Inspect SubscriptionManager.Subscriptions for custom data types"
    AlgorithmManager->>AlgorithmManager: "Build methodInvokers dictionary via reflection"
    AlgorithmManager->>Synchronizer: "StreamData()"
    deactivate AlgorithmManager
```

Sources: [Engine/AlgorithmManager.cs:120-167]()

## Main Time-Step Loop and TimeSlice Processing

The core execution loop inside `AlgorithmManager.Run` consumes data updates from the `ISynchronizer` stream [Engine/AlgorithmManager.cs:186](). Each emitted `TimeSlice` contains consolidated market data, universe selections, and security changes for that instant.

Title: Time-Step Processing Execution Flow
```mermaid
graph TB
    Stream["synchronizer.StreamData()"] --> GetNext["Get Next TimeSlice"]
    GetNext --> IsTimePulse{"IsTimePulse?"}
    IsTimePulse -->|Yes| SetTime["algorithm.SetDateTime(slice.Time)"]
    IsTimePulse -->|No| ProcessSlice["Process TimeSlice Data"]
    
    ProcessSlice --> UpdSec["Update Securities & Prices"]
    UpdSec --> ScanModels["Scan Security Models (Hourly)"]
    ScanModels --> CacheData["Cache Universe Data"]
    CacheData --> MarginCheck["Check Margin Calls"]
    MarginCheck --> UserEvents["Invoke Event Handlers (OnData, etc.)"]
    UserEvents --> EndStep["algorithm.OnEndOfTimeStep()"]
    
    SetTime --> LoopEnd["Continue Loop"]
    EndStep --> LoopEnd
```

Sources: [Engine/AlgorithmManager.cs:186-582]()

### TimeSlice Data Structures

The `TimeSlice` object encapsulates all state changes for a given time step:

| Property / Component | Type | Description |
|----------------------|------|-------------|
| `Time` | `DateTime` | The current UTC time of the data slice [Engine/DataFeeds/TimeSlice.cs:34]() |
| `Slice` | `Slice` | Dictionary container for market data (`TradeBar`, `QuoteBar`, `Tick`, etc.) [Engine/DataFeeds/TimeSlice.cs:44]() |
| `SecurityChanges` | `SecurityChanges` | Added and removed securities from universe selection [Engine/DataFeeds/TimeSlice.cs:54]() |
| `IsTimePulse` | `bool` | Flag indicating whether the slice contains only a time advancement without market data [Engine/DataFeeds/TimeSlice.cs:79]() |

Sources: [Engine/DataFeeds/TimeSlice.cs:30-80]()

## Security, Portfolio, and Model Management

During each time step, `AlgorithmManager` updates security states, evaluates periodic model scans, and handles cash adjustments.

1. **Security Price Updates**: Prices and quotes in `TimeSlice.SecuritiesUpdateData` are applied to each `Security` instance [Engine/AlgorithmManager.cs:244-253]().
2. **Security Model Scanning**: On an hourly boundary (`nextSecurityModelScan`), security models such as settlement and margin interest are evaluated [Engine/AlgorithmManager.cs:255-266]().
3. **Universe Data Caching**: Fundamental and custom universe data are injected into security caches [Engine/AlgorithmManager.cs:268-283]().
4. **CashBook Updates**: Currency conversion rates and cash balances are synchronized [Engine/AlgorithmManager.cs:285-296]().

Sources: [Engine/AlgorithmManager.cs:244-296]()

## Corporate Actions and Margin Calls

### Corporate Actions Processing
Corporate actions such as delistings, dividends, and stock splits are extracted from the `TimeSlice` and routed to algorithm hooks:
- **Delistings**: Processed via `algorithm.OnDelistings()` [Engine/AlgorithmManager.cs:298-315]()
- **Dividends**: Processed via `algorithm.OnDividends()` [Engine/AlgorithmManager.cs:317-324]()
- **Splits**: Processed via `algorithm.OnSplits()` [Engine/AlgorithmManager.cs:326-335]()

Sources: [Engine/AlgorithmManager.cs:298-335]()

### Margin Call Management
Margin checks occur at configured intervals (`marginCallFrequency`, default 5 minutes) [Engine/AlgorithmManager.cs:132-136]() via `Portfolio.MarginCallModel` [Engine/AlgorithmManager.cs:344-395]().

Title: Margin Call and Event Routing Code-Space Architecture
```mermaid
graph TB
    AlgorithmManagerRun["AlgorithmManager.Run()"] --> MarginCheck["Evaluate marginCallFrequency"]
    MarginCheck -->|Time elapsed| GetMarginCalls["Portfolio.MarginCallModel.GetMarginCallOrders()"]
    GetMarginCalls --> HasOrders{"Orders Required?"}
    
    HasOrders -->|Warning Only| OnMarginCallWarning["algorithm.OnMarginCallWarning()"]
    HasOrders -->|Action Required| OnMarginCall["algorithm.OnMarginCall(orders)"]
    OnMarginCall --> ExecMargin["Portfolio.MarginCallModel.ExecuteMarginCall()"]
    
    AlgorithmManagerRun --> CorporateActions["Process TimeSlice Corporate Actions"]
    CorporateActions --> OnSplits["algorithm.OnSplits(splits)"]
    CorporateActions --> OnDividends["algorithm.OnDividends(dividends)"]
    CorporateActions --> OnDelistings["algorithm.OnDelistings(delistings)"]
```

Sources: [Engine/AlgorithmManager.cs:298-395]()

## OnData Invocation and Python Interoperability

The final phase of the time-step loop invokes user-defined event handlers on the algorithm instance.

1. **Slice Data**: If an active slice or custom data exists, `algorithm.OnData(slice)` is invoked [Engine/AlgorithmManager.cs:510-520]().
2. **Custom Data Invocation**: Reflection-based `methodInvokers` execute type-specific `OnData` methods for custom data feeds [Engine/AlgorithmManager.cs:530-550]().
3. **Python Bridge**: When running Python algorithms, `AlgorithmPythonWrapper` forwards these invocations across the Python.NET boundary to the user's python methods [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:130-132]().

Sources: [Engine/AlgorithmManager.cs:510-550](), [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:130-132]()

---

# Page: Result Handling

# Result Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/CustomVolatilityModelAlgorithm.cs](Algorithm.CSharp/CustomVolatilityModelAlgorithm.cs)
- [Algorithm.CSharp/SplitOnTradeBuilderRegressionAlgorithm.cs](Algorithm.CSharp/SplitOnTradeBuilderRegressionAlgorithm.cs)
- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/BaseSeries.cs](Common/BaseSeries.cs)
- [Common/Candlestick.cs](Common/Candlestick.cs)
- [Common/CandlestickSeries.cs](Common/CandlestickSeries.cs)
- [Common/Chart.cs](Common/Chart.cs)
- [Common/ChartPoint.cs](Common/ChartPoint.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Interfaces/ITradeBuilder.cs](Common/Interfaces/ITradeBuilder.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Packets/BacktestResultPacket.cs](Common/Packets/BacktestResultPacket.cs)
- [Common/Packets/BacktestResultParameters.cs](Common/Packets/BacktestResultParameters.cs)
- [Common/Packets/BaseResultParameters.cs](Common/Packets/BaseResultParameters.cs)
- [Common/Packets/LiveResultPacket.cs](Common/Packets/LiveResultPacket.cs)
- [Common/Packets/LiveResultParameters.cs](Common/Packets/LiveResultParameters.cs)
- [Common/Result.cs](Common/Result.cs)
- [Common/Securities/Positions/PortfolioMarginChart.cs](Common/Securities/Positions/PortfolioMarginChart.cs)
- [Common/Series.cs](Common/Series.cs)
- [Common/SeriesSampler.cs](Common/SeriesSampler.cs)
- [Common/Statistics/AlgorithmPerformance.cs](Common/Statistics/AlgorithmPerformance.cs)
- [Common/Statistics/PerformanceMetrics.cs](Common/Statistics/PerformanceMetrics.cs)
- [Common/Statistics/PortfolioStatistics.cs](Common/Statistics/PortfolioStatistics.cs)
- [Common/Statistics/Statistics.cs](Common/Statistics/Statistics.cs)
- [Common/Statistics/StatisticsBuilder.cs](Common/Statistics/StatisticsBuilder.cs)
- [Common/Statistics/Trade.cs](Common/Statistics/Trade.cs)
- [Common/Statistics/TradeBuilder.cs](Common/Statistics/TradeBuilder.cs)
- [Common/Statistics/TradeStatistics.cs](Common/Statistics/TradeStatistics.cs)
- [Common/Util/CandlestickJsonConverter.cs](Common/Util/CandlestickJsonConverter.cs)
- [Common/Util/CashAmountUtil.cs](Common/Util/CashAmountUtil.cs)
- [Common/Util/SeriesJsonConverter.cs](Common/Util/SeriesJsonConverter.cs)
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
- [Tests/Common/CandlestickSeriesTests.cs](Tests/Common/CandlestickSeriesTests.cs)
- [Tests/Common/SeriesSamplerTests.cs](Tests/Common/SeriesSamplerTests.cs)
- [Tests/Common/SeriesTests.cs](Tests/Common/SeriesTests.cs)
- [Tests/Common/Statistics/AnnualPerformanceTests.cs](Tests/Common/Statistics/AnnualPerformanceTests.cs)
- [Tests/Common/Statistics/PortfolioStatisticsTests.cs](Tests/Common/Statistics/PortfolioStatisticsTests.cs)
- [Tests/Common/Statistics/TrackingErrorTests.cs](Tests/Common/Statistics/TrackingErrorTests.cs)
- [Tests/Common/Statistics/TradeBuilderTests.cs](Tests/Common/Statistics/TradeBuilderTests.cs)
- [Tests/Common/Statistics/TradeStatisticsTests.cs](Tests/Common/Statistics/TradeStatisticsTests.cs)
- [Tests/Common/Util/CandlestickJsonConverterTests.cs](Tests/Common/Util/CandlestickJsonConverterTests.cs)
- [Tests/Common/Util/SeriesJsonConverterTests.cs](Tests/Common/Util/SeriesJsonConverterTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)

</details>



This page documents the result handling architecture in LEAN, responsible for capturing algorithm performance, calculating statistics, generating charts, and managing the data flow between the engine and the user interface or storage.

---

## Architecture Overview

The result handling system is built around the `IResultHandler` interface, which defines the contract for capturing and communicating algorithm state. The architecture utilizes a base class, `BaseResultsHandler`, to provide common functionality for both backtesting and live trading environments.

### Result Handler Class Hierarchy

```mermaid
graph TD
    subgraph "Interfaces"
        IResultHandler["IResultHandler"]
        IStatisticsService["IStatisticsService"]
    end

    subgraph "Implementations"
        BaseResultsHandler["BaseResultsHandler (Abstract)"]
        BacktestingResultHandler["BacktestingResultHandler"]
        LiveTradingResultHandler["LiveTradingResultHandler"]
    end

    IStatisticsService -- "Inherited by" --> IResultHandler
    IResultHandler -- "Implemented by" --> BaseResultsHandler
    BaseResultsHandler -- "Specialized by" --> BacktestingResultHandler
    BaseResultsHandler -- "Specialized by" --> LiveTradingResultHandler

    subgraph "Engine Integration"
        Engine["Engine.Run()"]
        AlgorithmManager["AlgorithmManager.Run()"]
    end

    Engine -- "Initializes" --> IResultHandler
    AlgorithmManager -- "Invokes Sample()" --> IResultHandler
```

Sources: [Engine/Results/IResultHandler.cs:34-45](), [Engine/Results/BaseResultsHandler.cs:43-45](), [Engine/Results/BacktestingResultHandler.cs:39-40](), [Engine/Results/LiveTradingResultHandler.cs:45-46]()

---

## Core Components

### BaseResultsHandler
The `BaseResultsHandler` implements the shared logic for managing charts, logs, and statistics. It maintains a thread-safe messaging queue and a background thread to process packets.

**Key Data Structures:**
*   **`Messages`**: A `ConcurrentQueue<Packet>` used to store outgoing data packets [Engine/Results/BaseResultsHandler.cs:181]().
*   **`Charts`**: A `ConcurrentDictionary<string, Chart>` holding all series data for the algorithm [Engine/Results/BaseResultsHandler.cs:186]().
*   **`LogStore`**: A list of `LogEntry` objects for persistent storage [Engine/Results/BaseResultsHandler.cs:191]().

Sources: [Engine/Results/BaseResultsHandler.cs:43-200]()

### BacktestingResultHandler
Optimized for high-speed historical simulation. It aggregates data and sends periodic updates (typically every 3 seconds) to avoid overwhelming the messaging system.

*   **Sampling Strategy**: Resamples data based on the backtest duration to fit approximately 4,000 data points [Engine/Results/BacktestingResultHandler.cs:41-42]().
*   **Update Loop**: The `Update()` method captures delta orders and delta charts since the last update [Engine/Results/BacktestingResultHandler.cs:148-180]().

Sources: [Engine/Results/BacktestingResultHandler.cs:39-143]()

### LiveTradingResultHandler
Designed for real-time responsiveness. It handles constant price updates, equity fluctuations, and order status changes.

*   **Update Frequency**: Uses more aggressive sampling (e.g., 2-second resample period) [Engine/Results/LiveTradingResultHandler.cs:91]().
*   **Packet Splitting**: Large result sets are split into multiple packets (e.g., streaming 3 charts at a time) to ensure low-latency delivery [Engine/Results/LiveTradingResultHandler.cs:95-96]().

Sources: [Engine/Results/LiveTradingResultHandler.cs:45-150]()

---

## Data Flow and Implementation

### Result Generation Pipeline

The following diagram illustrates how algorithm events are transformed into result packets and sent to the messaging handler.

```mermaid
sequenceDiagram
    participant ALGO as QCAlgorithm
    participant AM as AlgorithmManager
    participant RH as IResultHandler
    participant MH as IMessagingHandler

    ALGO->>AM: OnData / Trade
    AM->>RH: Sample(time)
    RH->>RH: Calculate Statistics
    RH->>RH: Update Charts (Delta)
    RH->>RH: Enqueue(Packet)
    
    Note over RH: Background Thread (Run)
    RH->>RH: Dequeue Packet
    RH->>MH: Send(Packet)
```

Sources: [Engine/AlgorithmManager.cs:120-121](), [Engine/Results/BaseResultsHandler.cs:117-132](), [Engine/Results/BaseResultsHandler.cs:676-685]()

### Key Functions

| Function | Class | Description |
| :--- | :--- | :--- |
| `Initialize` | `BaseResultsHandler` | Sets up API, Messaging, and Transaction handlers [Engine/Results/BaseResultsHandler.cs:205-230](). |
| `Sample` | `BaseResultsHandler` | Samples equity, benchmark, and performance metrics [Engine/Results/BaseResultsHandler.cs:676-784](). |
| `Update` | `BacktestingResultHandler` | Periodically builds delta packets for charts and orders [Engine/Results/BacktestingResultHandler.cs:148-243](). |
| `Run` | `LiveTradingResultHandler` | Primary loop for processing the `Messages` queue in live mode [Engine/Results/LiveTradingResultHandler.cs:117-150](). |

Sources: [Engine/Results/BaseResultsHandler.cs:205-784](), [Engine/Results/BacktestingResultHandler.cs:148-243](), [Engine/Results/LiveTradingResultHandler.cs:117-150]()

---

## Result Packet Structure

Result handlers wrap data in specific packet types for transmission.

### BacktestResultPacket vs LiveResultPacket

| Feature | `BacktestResultPacket` | `LiveResultPacket` |
| :--- | :--- | :--- |
| **Class** | `BacktestResultPacket` | `LiveResultPacket` |
| **Statistics** | Final aggregate statistics | Current runtime statistics |
| **Charts** | Complete historical series | Delta updates / Current state |
| **Orders** | Full order dictionary | Recent order updates |
| **Frequency** | Periodic + Final completion | Real-time streaming |

Sources: [Common/Packets/BacktestResultPacket.cs:26-50](), [Common/Packets/LiveResultPacket.cs:27-50]()

---

## Statistics Calculation

Statistics are calculated using the `StatisticsBuilder` and `PortfolioStatistics` classes. The `BaseResultsHandler` orchestrates this process during the `Sample` method and at the end of the algorithm execution.

**Calculated Metrics include:**
*   Sharpe Ratio
*   Information Ratio
*   Max Drawdown
*   Total Trades
*   Compounding Annual Return

Sources: [Engine/Results/BaseResultsHandler.cs:891-974](), [Common/Statistics/StatisticsBuilder.cs:1-100]()

---

## Chart Generation

LEAN uses a tiered charting system:
1.  **Algorithm Plots**: User-defined plots via `QCAlgorithm.Plot()` [Algorithm/QCAlgorithm.cs:1-100]().
2.  **System Charts**: Automatically generated charts like "Strategy Equity" and "Benchmark" [Engine/Results/BaseResultsHandler.cs:70-85]().

**Chart Aggregation Logic:**
The `SeriesSampler` is used to downsample high-resolution data into a format suitable for web visualization, ensuring that even long-running backtests remain performant in the UI.

Sources: [Engine/Results/BaseResultsHandler.cs:676-784](), [Common/SeriesSampler.cs:1-50]()

---

# Page: Setup Handlers

# Setup Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/EquitySplitHoldingsDailyRegressionAlgorithm.cs](Algorithm.CSharp/EquitySplitHoldingsDailyRegressionAlgorithm.cs)
- [Algorithm.CSharp/EquitySplitHoldingsHourRegressionAlgorithm.cs](Algorithm.CSharp/EquitySplitHoldingsHourRegressionAlgorithm.cs)
- [Algorithm.CSharp/EquitySplitHoldingsMinuteRegressionAlgorithm.cs](Algorithm.CSharp/EquitySplitHoldingsMinuteRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionTimeSliceRegressionAlgorithm.cs](Algorithm.CSharp/OptionTimeSliceRegressionAlgorithm.cs)
- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Util/CashAmountUtil.cs](Common/Util/CashAmountUtil.cs)
- [Engine/AlgorithmManager.cs](Engine/AlgorithmManager.cs)
- [Engine/DataFeeds/BacktestingFutureChainProvider.cs](Engine/DataFeeds/BacktestingFutureChainProvider.cs)
- [Engine/DataFeeds/BacktestingOptionChainProvider.cs](Engine/DataFeeds/BacktestingOptionChainProvider.cs)
- [Engine/DataFeeds/LiveFutureChainProvider.cs](Engine/DataFeeds/LiveFutureChainProvider.cs)
- [Engine/DataFeeds/LiveOptionChainProvider.cs](Engine/DataFeeds/LiveOptionChainProvider.cs)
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
- [Engine/Setup/SetupHandlerParameters.cs](Engine/Setup/SetupHandlerParameters.cs)
- [Tests/Common/AlgorithmConfigurationTests.cs](Tests/Common/AlgorithmConfigurationTests.cs)
- [Tests/Common/Securities/Options/OptionChainProviderTests.cs](Tests/Common/Securities/Options/OptionChainProviderTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/DataFeeds/BacktestingFutureChainProviderTests.cs](Tests/Engine/DataFeeds/BacktestingFutureChainProviderTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BacktestingSetupHandlerTests.cs](Tests/Engine/Setup/BacktestingSetupHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)

</details>



## Purpose and Scope

Setup Handlers are responsible for initializing the algorithm instance, configuring its runtime environment, and preparing it for execution in either backtesting or live trading modes. This includes creating algorithm instances from assemblies, initializing the brokerage connection, setting up starting capital and dates, loading existing positions and orders (for live trading), and determining warmup requirements.

For information about the main engine orchestration, see [Engine Architecture](3.1). For result handling, see [Result Handling](3.3).

## Overview

The setup handler system provides a pluggable interface for different initialization strategies depending on the execution mode. The core abstraction is `ISetupHandler`, with two primary implementations:

- **`BacktestingSetupHandler`**: Initializes algorithms for historical simulations.
- **`BrokerageSetupHandler`**: Initializes algorithms for live trading with real brokerage connections.

Both implementations share common functionality through `BaseSetupHandler`, which provides shared initialization logic such as setting up currency conversions and data feeds.

### Component Relationship Diagram

Title: "Setup Handler Class Hierarchy and Data Flow"
```mermaid
graph TB
    ISetupHandler["ISetupHandler"]
    BacktestingSetupHandler["BacktestingSetupHandler"]
    BrokerageSetupHandler["BrokerageSetupHandler"]
    BaseSetupHandler["BaseSetupHandler"]
    
    ISetupHandler --> BacktestingSetupHandler
    ISetupHandler --> BrokerageSetupHandler
    
    BacktestingSetupHandler -.uses.-> BaseSetupHandler
    BrokerageSetupHandler -.uses.-> BaseSetupHandler
    
    BacktestingSetupHandler -->|creates| BacktestingBrokerage["BacktestingBrokerage"]
    BrokerageSetupHandler -->|creates| IBrokerage["IBrokerage"]
    
    Loader["Loader"]
    BacktestingSetupHandler -.uses.-> Loader
    BrokerageSetupHandler -.uses.-> Loader
```
Sources: [Engine/Setup/ISetupHandler.cs:26-92](), [Engine/Setup/BacktestingSetupHandler.cs:34-135](), [Engine/Setup/BrokerageSetupHandler.cs:41-141](), [Engine/Setup/BaseSetupHandler.cs:32-41]()

## ISetupHandler Interface

The `ISetupHandler` interface defines the contract that all setup handlers must implement:

| Member | Type | Description |
|--------|------|-------------|
| `WorkerThread` | Property | The worker thread instance for isolator execution. |
| `Errors` | Property | List of exceptions encountered during initialization. |
| `MaximumRuntime` | Property | Maximum allowed runtime for the algorithm. |
| `StartingPortfolioValue` | Property | Initial capital for the algorithm. |
| `StartingDate` | Property | Start date for backtesting or live deployment. |
| `MaxOrders` | Property | Maximum number of orders allowed. |
| `CreateAlgorithmInstance()` | Method | Creates an `IAlgorithm` instance from an assembly. |
| `CreateBrokerage()` | Method | Creates an `IBrokerage` instance. |
| `Setup()` | Method | Primary initialization method. |

Sources: [Engine/Setup/ISetupHandler.cs:26-92]()

## BacktestingSetupHandler

### Overview
`BacktestingSetupHandler` processes the algorithm `Initialize` method and sets up the internal state for historical simulation [Engine/Setup/BacktestingSetupHandler.cs:32-34](). It defaults the starting date to 1998-01-01 [Engine/Setup/BacktestingSetupHandler.cs:88-88]() and sets a maximum runtime of 300 seconds [Engine/Setup/BacktestingSetupHandler.cs:86-86]().

### Algorithm Instance Creation
The `CreateAlgorithmInstance` method uses the `Loader` class to instantiate the algorithm. It checks for debugging configurations and uses `TryCreateAlgorithmInstanceWithIsolator` to enforce RAM allocation limits [Engine/Setup/BacktestingSetupHandler.cs:97-116]().

### Brokerage Creation
For backtesting, it always creates a `BacktestingBrokerage` instance [Engine/Setup/BacktestingSetupHandler.cs:118-129]().

Title: "Backtesting Initialization Sequence"
```mermaid
sequenceDiagram
    participant Engine["Engine.Run()"]
    participant BSH["BacktestingSetupHandler"]
    participant Loader["Loader"]
    participant Algo["IAlgorithm"]
    
    Engine->>BSH: CreateAlgorithmInstance(job, assemblyPath)
    BSH->>Loader: new Loader(...)
    Loader->>Algo: Activator.CreateInstance() / Python Import
    BSH-->>Engine: algorithm
    
    Engine->>BSH: Setup(parameters)
    BSH->>Algo: SetParameters(job.Parameters)
    BSH->>Algo: Initialize()
    BSH->>Algo: SetStartDate(job.PeriodStart)
    BSH->>Algo: SetEndDate(job.PeriodFinish)
    BSH->>Algo: PostInitialize()
```
Sources: [Engine/Setup/BacktestingSetupHandler.cs:97-267](), [Engine/Engine.cs:119-119]()

## BrokerageSetupHandler

### Overview
`BrokerageSetupHandler` initializes the algorithm using values retrieved from a live brokerage account [Engine/Setup/BrokerageSetupHandler.cs:38-41](). It synchronizes cash balances, open orders, and existing holdings to ensure the algorithm state matches the real account.

### Live Brokerage Creation
It resolves the correct `IBrokerageFactory` using the `Composer` based on the brokerage name in the `LiveNodePacket` [Engine/Setup/BrokerageSetupHandler.cs:120-132]().

### Synchronization Workflow
1. **Connect**: Establishes connection to the brokerage [Engine/Setup/BrokerageSetupHandler.cs:214-214]().
2. **Initialize**: Calls the algorithm's `Initialize()` method [Engine/Setup/BrokerageSetupHandler.cs:257-257]().
3. **Load Cash**: Retrieves balances via `brokerage.GetCashBalance()` and updates `algorithm.Portfolio` [Engine/Setup/BrokerageSetupHandler.cs:369-395]().
4. **Load Holdings**: Retrieves positions via `brokerage.GetAccountHoldings()` [Engine/Setup/BrokerageSetupHandler.cs:400-468]().
5. **Load Orders**: Retrieves open orders via `brokerage.GetOpenOrders()` and adds them to the `TransactionHandler` [Engine/Setup/BrokerageSetupHandler.cs:478-506]().

Title: "Brokerage Account Synchronization"
```mermaid
graph TD
    Start["Setup()"] --> Connect["brokerage.Connect()"]
    Connect --> InitAlgo["algorithm.Initialize()"]
    InitAlgo --> SyncCash["LoadCashBalance()"]
    SyncCash --> SyncHoldings["LoadExistingHoldingsAndOrders()"]
    
    SyncCash --> GetCash["brokerage.GetCashBalance()"]
    GetCash --> SetCash["algorithm.Portfolio.SetCash()"]
    
    SyncHoldings --> GetHold["brokerage.GetAccountHoldings()"]
    GetHold --> AddSec["GetOrAddUnrequestedSecurity()"]
    AddSec --> SetHold["security.Holdings.SetHoldings()"]
```
Sources: [Engine/Setup/BrokerageSetupHandler.cs:148-367](), [Engine/Setup/BrokerageSetupHandler.cs:400-506]()

## Algorithm Instance Loading (Loader)

The `Loader` class manages the memory and exception space of the user algorithm [AlgorithmFactory/Loader.cs:34-37](). It supports both C# (IL) and Python languages [AlgorithmFactory/Loader.cs:132-141]().

### Python Integration
When loading a Python algorithm, the `Loader` uses `Py.Import` to load the module and searches for a type that inherits from `QCAlgorithm` [AlgorithmFactory/Loader.cs:154-175](). The resulting instance is wrapped in an `AlgorithmPythonWrapper` [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:50-51]().

Sources: [AlgorithmFactory/Loader.cs:113-145](), [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs:89-127]()

## Parameter Setting and Warmup

### Parameters
Algorithm parameters are injected into the algorithm during the setup phase. The handler converts parameters from the job packet into a dictionary and calls `algorithm.SetParameters()` [Engine/Setup/BacktestingSetupHandler.cs:188-190]().

### Warmup Period Determination
The engine determines the warmup period by calling `algorithm.PostInitialize()`. This triggers logic within `QCAlgorithm` to calculate the start time based on `_warmupTimeSpan` or `_warmupBarCount` [Algorithm/QCAlgorithm.cs:831-849]().

Title: "Warmup Time Calculation"
```mermaid
graph LR
    PostInit["PostInitialize()"] --> GetWarmup["TryGetWarmupHistoryStartTime()"]
    GetWarmup --> CheckCount["_warmupBarCount?"]
    GetWarmup --> CheckSpan["_warmupTimeSpan?"]
    
    CheckCount -->|Yes| HistoryReq["CreateBarCountHistoryRequests()"]
    CheckSpan -->|Yes| SubTime["StartTime - TimeSpan"]
    
    HistoryReq --> Result["Earliest StartTime from History"]
    SubTime --> Result
```
Sources: [Algorithm/QCAlgorithm.cs:831-849](), [Algorithm/QCAlgorithm.cs:150-151]()

## BaseSetupHandler Shared Logic

`BaseSetupHandler` provides static utilities used by all setup handlers:
- **`SetupCurrencyConversions`**: Ensures that if the algorithm uses multiple currencies, the necessary conversion data feeds are added [Engine/Setup/BaseSetupHandler.cs:111-168]().
- **`GetConfiguredDataFeeds`**: Reads the `security-data-feeds` configuration to determine if custom tick types are required for specific security types [Engine/Setup/BaseSetupHandler.cs:195-200]().

Sources: [Engine/Setup/BaseSetupHandler.cs:111-200]()

---

# Page: Real-Time Handlers and Messaging

# Real-Time Handlers and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/DefaultSchedulingSymbolRegressionAlgorithm.cs](Algorithm.CSharp/DefaultSchedulingSymbolRegressionAlgorithm.cs)
- [Algorithm.Python/DefaultSchedulingSymbolRegressionAlgorithm.py](Algorithm.Python/DefaultSchedulingSymbolRegressionAlgorithm.py)
- [Common/Interfaces/IMessagingHandler.cs](Common/Interfaces/IMessagingHandler.cs)
- [Common/Messages/Messages.Notifications.cs](Common/Messages/Messages.Notifications.cs)
- [Common/Messages/Messages.Optimizer.Objectives.cs](Common/Messages/Messages.Optimizer.Objectives.cs)
- [Common/Messages/Messages.Optimizer.Parameters.cs](Common/Messages/Messages.Optimizer.Parameters.cs)
- [Common/Messages/Messages.Python.cs](Common/Messages/Messages.Python.cs)
- [Common/Notifications/Notification.cs](Common/Notifications/Notification.cs)
- [Common/Notifications/NotificationJsonConverter.cs](Common/Notifications/NotificationJsonConverter.cs)
- [Common/Notifications/NotificationManager.cs](Common/Notifications/NotificationManager.cs)
- [Common/Optimizer/Objectives/ExtremumJsonConverter.cs](Common/Optimizer/Objectives/ExtremumJsonConverter.cs)
- [Common/Packets/AlgorithmStatusPacket.cs](Common/Packets/AlgorithmStatusPacket.cs)
- [Common/Scheduling/BaseScheduleRules.cs](Common/Scheduling/BaseScheduleRules.cs)
- [Common/Scheduling/DateRules.cs](Common/Scheduling/DateRules.cs)
- [Common/Scheduling/FluentScheduledEventBuilder.cs](Common/Scheduling/FluentScheduledEventBuilder.cs)
- [Common/Scheduling/IEventSchedule.cs](Common/Scheduling/IEventSchedule.cs)
- [Common/Scheduling/ScheduleManager.cs](Common/Scheduling/ScheduleManager.cs)
- [Common/Scheduling/ScheduledEvent.cs](Common/Scheduling/ScheduledEvent.cs)
- [Common/Scheduling/ScheduledEventException.cs](Common/Scheduling/ScheduledEventException.cs)
- [Common/Scheduling/TimeRules.cs](Common/Scheduling/TimeRules.cs)
- [Common/Util/Validate.cs](Common/Util/Validate.cs)
- [Engine/RealTime/BacktestingRealTimeHandler.cs](Engine/RealTime/BacktestingRealTimeHandler.cs)
- [Engine/RealTime/IRealTimeHandler.cs](Engine/RealTime/IRealTimeHandler.cs)
- [Engine/RealTime/LiveTradingRealTimeHandler.cs](Engine/RealTime/LiveTradingRealTimeHandler.cs)
- [Messaging/EventMessagingHandler.cs](Messaging/EventMessagingHandler.cs)
- [Messaging/Messaging.cs](Messaging/Messaging.cs)
- [Messaging/StreamingMessageHandler.cs](Messaging/StreamingMessageHandler.cs)
- [Tests/Common/Notifications/NotificationEmailTests.cs](Tests/Common/Notifications/NotificationEmailTests.cs)
- [Tests/Common/Notifications/NotificationFtpTests.cs](Tests/Common/Notifications/NotificationFtpTests.cs)
- [Tests/Common/Notifications/NotificationJsonConverterTests.cs](Tests/Common/Notifications/NotificationJsonConverterTests.cs)
- [Tests/Common/Notifications/NotificationManagerTests.cs](Tests/Common/Notifications/NotificationManagerTests.cs)
- [Tests/Common/Scheduling/DateRulesTests.cs](Tests/Common/Scheduling/DateRulesTests.cs)
- [Tests/Common/Scheduling/ScheduledEventTests.cs](Tests/Common/Scheduling/ScheduledEventTests.cs)
- [Tests/Common/Scheduling/TimeRulesTests.cs](Tests/Common/Scheduling/TimeRulesTests.cs)
- [Tests/Common/Securities/Forex/ForexTests.cs](Tests/Common/Securities/Forex/ForexTests.cs)
- [Tests/Common/Util/ValidateTests.cs](Tests/Common/Util/ValidateTests.cs)
- [Tests/Messaging/StreamingMessageHandlerTests.cs](Tests/Messaging/StreamingMessageHandlerTests.cs)

</details>



The real-time handler and messaging subsystem governs asynchronous event scheduling, time monitoring, and inter-process communication within the LEAN engine. The **Real-Time Handler** (`IRealTimeHandler`) manages scheduled algorithm callbacks (`ScheduledEvent`), adapting its execution model between deterministic fast-forwarding in backtests and active background thread polling in live trading. Simultaneously, the **Messaging System** (`IMessagingHandler`) provides a unified pipeline for dispatching engine packets (`Packet`), runtime errors, logs, debug messages, and multi-channel user notifications (`Notification`).

---

## 1. Real-Time Handler Architecture (`IRealTimeHandler`)

LEAN abstracts time-based event processing through the `IRealTimeHandler` interface, with its concrete base implementation located in `BaseRealTimeHandler` and specialized variants for backtesting and live trading.

### Backtesting Real-Time Handler
In backtest mode, time is dictated by incoming market data updates rather than wall-clock time. `BacktestingRealTimeHandler` does not run an independent background thread. Instead, the engine advances time synchronously by calling `SetTime(DateTime time)` and `ScanPastEvents(DateTime time)` during step execution [Engine/RealTime/BacktestingRealTimeHandler.cs:32-149](). Scheduled events are sorted chronologically, and any events whose trigger time falls at or before the current time step are executed within the algorithm thread.

### Live Trading RealTime Handler
In live mode, `LiveTradingRealTimeHandler` inherits from `BacktestingRealTimeHandler` and introduces an asynchronous background polling thread [Engine/RealTime/LiveTradingRealTimeHandler.cs:33-120](). The thread executes a `Run()` loop that wakes up every second (`WaitTillNextSecond`), evaluates active `ScheduledEvent` triggers against `TimeProvider.GetUtcNow()`, and consumes events through the isolator limit provider [Engine/RealTime/LiveTradingRealTimeHandler.cs:93-116](). It also manages periodic database refreshes for market hours and symbol properties [Engine/RealTime/LiveTradingRealTimeHandler.cs:64-79]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["IRealTimeHandler"] --> B["BaseRealTimeHandler"]
        B --> C["BacktestingRealTimeHandler"]
        B --> D["LiveTradingRealTimeHandler"]
        C -->|Synchronous Step| E["SetTime(DateTime time)"]
        C -->|Catch-up| F["ScanPastEvents(DateTime time)"]
        D -->|Asynchronous Thread| G["Run()"]
        G -->|Every Second| H["WaitTillNextSecond(DateTime time)"]
        H --> I["ScheduledEvents.OrderBySafe()"]
        I --> J["IsolatorLimitProvider.Consume()"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Real-Time Handler Architecture and Execution Flow.*

**Sources:** `Engine/RealTime/LiveTradingRealTimeHandler.cs:33-140`, `Engine/RealTime/BacktestingRealTimeHandler.cs:32-120`

---

## 2. Event Scheduling System

Algorithms define time-based triggers via the fluent API exposed by `ScheduleManager`, which orchestrates `DateRules` and `TimeRules` to populate `ScheduledEvent` instances [Common/Scheduling/ScheduleManager.cs:30-105]().

### Fluent Date and Time Rules
*   `DateRules`: Generates sets of applicable dates based on calendar days, specific dates, or exchange opening schedules via `IDateRule` implementations (e.g., `EveryDay()`, `MonthStart()`, `On()`) [Common/Scheduling/DateRules.cs:30-65]().
*   `TimeRules`: Computes exact UTC execution timestamps from local times, market open/close offsets, or intervals using `ITimeRule` implementations (e.g., `At()`, `AfterMarketOpen()`, `Midnight`) [Common/Scheduling/TimeRules.cs:30-70]().

### ScheduledEvent Execution
`ScheduledEvent` encapsulates an event name, an underlying enumerator yielding UTC trigger timestamps (`_orderedEventUtcTimes`), and a callback delegate (`Action<string, DateTime>`) [Common/Scheduling/ScheduledEvent.cs:27-85](). When scanned, it advances its internal cursor and triggers execution if the current UTC time exceeds `NextEventUtcTime` [Common/Scheduling/ScheduledEvent.cs:152-174]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        K["ScheduleManager"] --> L["DateRules"]
        K --> M["TimeRules"]
        L --> N["IDateRule"]
        M --> O["ITimeRule"]
        N --> P["ScheduledEvent"]
        O --> P
        P --> Q["NextEventUtcTime"]
        P --> R["Scan(DateTime utcTime)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Event Scheduling Pipeline.*

**Sources:** `Common/Scheduling/ScheduleManager.cs:30-105`, `Common/Scheduling/DateRules.cs:30-65`, `Common/Scheduling/TimeRules.cs:30-70`, `Common/Scheduling/ScheduledEvent.cs:27-85`

---

## 3. Messaging and Notification Pipeline

The engine communicates engine status, logs, debugging traces, and errors to external listeners using the `IMessagingHandler` interface [Common/Interfaces/IMessagingHandler.cs:25-60]().

### Messaging Implementations
*   `Messaging`: A local/desktop implementation that processes packets directly, routing `DebugPacket`, `LogPacket`, and `RuntimeErrorPacket` into LEAN's logging framework (`Log.Trace`, `Log.Error`), while dumping final backtest statistics upon completion [Messaging/Messaging.cs:27-108]().
*   `EventMessagingHandler`: An event-driven messaging handler designed for UI or remote integration. It buffers packets in a thread-safe queue (`_queue`) until loading completes (`LoadingComplete()`), then raises concrete C# events such as `DebugEvent`, `LogEvent`, `RuntimeErrorEvent`, and `BacktestResultEvent` [Messaging/EventMessagingHandler.cs:27-116]().

### Notification Pipeline
Algorithms invoke outbound notifications (`SendNotification`) using subclasses of the abstract `Notification` base class [Common/Notifications/Notification.cs:27-160](). Supported notification types include:
*   `NotificationEmail`: Sends email alerts with optional headers, subjects, and attachments.
*   `NotificationSms`: Dispatches SMS messages (restricted to 160 characters).
*   `NotificationWeb`: Posts arbitrary JSON/object payloads to custom webhooks.
*   `NotificationTelegram`: Forwards messages to Telegram chats or users via bot tokens.

```mermaid
graph TD
    subgraph "Code Entity Space"
        S["IMessagingHandler"] --> T["Messaging"]
        S --> U["EventMessagingHandler"]
        T -->|Send Packet| V["Log.Trace / Log.Error"]
        U -->|Queue & Flush| W["BacktestResultEvent / RuntimeErrorEvent"]
        X["Notification"] --> Y["NotificationEmail"]
        X --> Z["NotificationSms"]
        X --> AA["NotificationWeb"]
        X --> AB["NotificationTelegram"]
        AC["Messaging.SendNotification()"] --> X
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Messaging Pipeline and Notification Dispatch.*

**Sources:** `Common/Interfaces/IMessagingHandler.cs:25-60`, `Messaging/Messaging.cs:27-108`, `Messaging/EventMessagingHandler.cs:27-116`, `Common/Notifications/Notification.cs:27-160`

---

# Page: Data System

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm/QCAlgorithm.Universe.cs](Algorithm/QCAlgorithm.Universe.cs)
- [Common/Data/UniverseSelection/FuncUniverse.cs](Common/Data/UniverseSelection/FuncUniverse.cs)
- [Common/Data/UniverseSelection/FuturesChainUniverse.cs](Common/Data/UniverseSelection/FuturesChainUniverse.cs)
- [Common/Data/UniverseSelection/OptionChainUniverse.cs](Common/Data/UniverseSelection/OptionChainUniverse.cs)
- [Common/Data/UniverseSelection/Universe.cs](Common/Data/UniverseSelection/Universe.cs)
- [Common/Data/UniverseSelection/UserDefinedUniverse.cs](Common/Data/UniverseSelection/UserDefinedUniverse.cs)
- [Engine/DataFeeds/FileSystemDataFeed.cs](Engine/DataFeeds/FileSystemDataFeed.cs)
- [Engine/DataFeeds/IDataFeed.cs](Engine/DataFeeds/IDataFeed.cs)
- [Engine/DataFeeds/LiveTradingDataFeed.cs](Engine/DataFeeds/LiveTradingDataFeed.cs)
- [Engine/DataFeeds/SubscriptionDataReader.cs](Engine/DataFeeds/SubscriptionDataReader.cs)
- [Engine/DataFeeds/UniverseSelection.cs](Engine/DataFeeds/UniverseSelection.cs)
- [Engine/HistoricalData/BrokerageHistoryProvider.cs](Engine/HistoricalData/BrokerageHistoryProvider.cs)
- [Engine/HistoricalData/SineHistoryProvider.cs](Engine/HistoricalData/SineHistoryProvider.cs)
- [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs](Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs)
- [Engine/HistoricalData/SynchronizingHistoryProvider.cs](Engine/HistoricalData/SynchronizingHistoryProvider.cs)
- [Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs](Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs)

</details>



The Data System in LEAN is responsible for the acquisition, processing, synchronization, and delivery of all market data to algorithm instances. It supports both backtesting and live trading, handling multiple asset classes, data resolutions, and data types. The system is modular, with clear separation between data acquisition, subscription management, universe selection, and data delivery.

## System Overview

The Data System manages:

- Acquisition of data from local files, brokerages, and custom sources.
- Data normalization, mapping, and transformation.
- Subscription management for securities and universes.
- Dynamic universe selection and security membership.
- Historical data requests and live data streaming.
- Time synchronization and delivery of data slices to algorithms.

### High-Level Data System Architecture

```mermaid
flowchart TD
    subgraph DataSources
        Files["Local Files"]
        APIs["Remote APIs"]
        Custom["Custom Data"]
    end

    subgraph DataFeeds ["Data Feeds Layer"]
        FileSystemDataFeed["FileSystemDataFeed"]
        LiveTradingDataFeed["LiveTradingDataFeed"]
    end

    subgraph DataManagement ["Data Management"]
        DataManager["DataManager"]
        SubscriptionManager["SubscriptionManager"]
        UniverseSelection["UniverseSelection"]
        SubscriptionSynchronizer["SubscriptionSynchronizer"]
    end

    subgraph Algorithm ["Algorithm Execution"]
        QCAlgorithm["QCAlgorithm"]
    end

    Files --> FileSystemDataFeed
    APIs --> LiveTradingDataFeed
    Custom --> FileSystemDataFeed
    Custom --> LiveTradingDataFeed

    FileSystemDataFeed --> DataManager
    LiveTradingDataFeed --> DataManager
    SubscriptionManager --> DataManager
    UniverseSelection --> DataManager
    DataManager --> SubscriptionSynchronizer
    SubscriptionSynchronizer --> QCAlgorithm
```

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-89](), [Engine/DataFeeds/LiveTradingDataFeed.cs:41-111](), [Engine/DataFeeds/UniverseSelection.cs:33-100]()

## Key Components

### DataManager

The `DataManager` class is the central coordinator for all data operations in LEAN. It manages the lifecycle of data subscriptions, coordinates with the data feed, handles universe selection, and provides the interface between the algorithm and the data system.

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:100-103](), [Engine/DataFeeds/UniverseSelection.cs:77-93]()

### Data Feeds

Data feeds are responsible for acquiring and streaming data from various sources. LEAN provides two main implementations:

- `FileSystemDataFeed`: Reads historical data from local files for backtesting [Engine/DataFeeds/FileSystemDataFeed.cs:40-41]().
- `LiveTradingDataFeed`: Streams live data from brokerages and remote APIs for live trading [Engine/DataFeeds/LiveTradingDataFeed.cs:41-42]().

For details, see [Data Feed Architecture](#4.1).

#### Data Feed Class Hierarchy

```mermaid
classDiagram
    class IDataFeed {
        +bool IsActive
        +Initialize()
        +CreateSubscription()
        +RemoveSubscription()
        +Exit()
    }
    class FileSystemDataFeed {
        -IAlgorithm _algorithm
        -ITimeProvider _timeProvider
        -IDataProvider _dataProvider
        -SubscriptionCollection _subscriptions
        +CreateSubscription()
        +RemoveSubscription()
        #CreateEnumerator()
    }
    class LiveTradingDataFeed {
        -LiveNodePacket _job
        -IDataQueueHandler _dataQueueHandler
        -BaseDataExchange _customExchange
        +CreateSubscription()
        +RemoveSubscription()
    }
    IDataFeed <|-- FileSystemDataFeed
    FileSystemDataFeed <|-- LiveTradingDataFeed
```

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-115](), [Engine/DataFeeds/LiveTradingDataFeed.cs:41-155]()

### Data Types and Formats

LEAN uses a hierarchical data structure based on the `BaseData` class. Common types include `Tick`, `TradeBar`, and `QuoteBar`. Data is typically stored in CSV format and serialized/deserialized using the `LeanData` utility class.

For details, see [Data Types and Formats](#4.2).

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-89]()

### Universe Selection

The `UniverseSelection` class manages the dynamic addition and removal of securities. It applies selection logic (coarse, fine, or custom) to filter symbols and updates the algorithm's security collection.

For details, see [Universe Selection](#4.3).

Sources: [Engine/DataFeeds/UniverseSelection.cs:33-45](), [Engine/DataFeeds/UniverseSelection.cs:101-145]()

### Market Hours and Symbol Properties

The system relies on external databases (`market-hours-database.json` and `symbol-properties-database.csv`) to manage exchange hours, time zones, and asset-specific properties like lot sizes and pip values via `MarketHoursDatabase` and `SymbolPropertiesDatabase`.

For details, see [Market Hours and Symbol Properties](#4.4).

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:88-88]()

### Subscription Management

The `SubscriptionSynchronizer` bundles data from multiple subscriptions into a `TimeSlice`. It uses a pipeline of enumerators to handle fill-forward logic, corporate actions (splits/dividends), and synchronization across different time zones.

For details, see [Subscription Management](#4.5).

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-89](), [Engine/DataFeeds/SubscriptionDataReader.cs:39-165]()

## Data Flow Architecture

The Data System uses a pipeline architecture, where data flows from source to algorithm through several processing and synchronization stages.

### Data Flow Pipeline

```mermaid
flowchart LR
    subgraph DataSources
        LocalFiles["Local Files"]
        RemoteAPIs["Remote APIs"]
        CustomSources["Custom Sources"]
    end

    subgraph DataFeedLayer ["Data Feed Layer"]
        FileSystemDataFeed["FileSystemDataFeed"]
        LiveTradingDataFeed["LiveTradingDataFeed"]
    end

    subgraph DataReading ["Data Reading Layer"]
        SubscriptionDataReader["SubscriptionDataReader"]
        IDataQueueHandler["IDataQueueHandler"]
    end

    subgraph DataProcessing ["Data Processing Layer"]
        CorporateEventEnumerator["CorporateEventEnumerator"]
        FillForwardEnumerator["FillForwardEnumerator"]
        TimeSliceFactory["TimeSliceFactory"]
    end

    subgraph DataDelivery ["Data Delivery"]
        TimeSlice["TimeSlice"]
        Slice["Slice"]
    end

    LocalFiles --> FileSystemDataFeed
    RemoteAPIs --> LiveTradingDataFeed
    FileSystemDataFeed --> SubscriptionDataReader
    LiveTradingDataFeed --> IDataQueueHandler
    
    SubscriptionDataReader --> CorporateEventEnumerator
    IDataQueueHandler --> CorporateEventEnumerator
    
    CorporateEventEnumerator --> FillForwardEnumerator
    FillForwardEnumerator --> TimeSliceFactory
    TimeSliceFactory --> TimeSlice
    TimeSlice --> Slice
```

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:95-107](), [Engine/DataFeeds/LiveTradingDataFeed.cs:102-103](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:148-165]()

### Subscription Creation Flow

When an algorithm requests data for a security, the `DataManager` forwards the request to the active `IDataFeed`, which initializes the necessary readers and enumerators.

```mermaid
sequenceDiagram
    participant Alg as QCAlgorithm
    participant DM as DataManager
    participant DF as IDataFeed
    participant SDR as SubscriptionDataReader

    Alg->>DM: AddEquity("SPY")
    DM->>DF: CreateSubscription(request)
    DF->>SDR: Initialize(config)
    SDR-->>DF: IEnumerator<BaseData>
    DF-->>DM: Subscription
    DM-->>Alg: Security
```

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:118-136](), [Engine/DataFeeds/FileSystemDataFeed.cs:115-169](), [Engine/DataFeeds/SubscriptionDataReader.cs:172-185]()

## History Provider System

The `IHistoryProvider` system allows algorithms to fetch historical data for warming up indicators or performing analysis. `SubscriptionDataReaderHistoryProvider` specifically uses the local file system to fulfill these requests.

Sources: [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:37-80](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:87-98]()

---

# Page: Data Feed Architecture

# Data Feed Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Algorithm/QCAlgorithm.Universe.cs](Algorithm/QCAlgorithm.Universe.cs)
- [AlgorithmFactory/DebuggerHelper.cs](AlgorithmFactory/DebuggerHelper.cs)
- [Common/Api/Serialization/ProductJsonConverter.cs](Common/Api/Serialization/ProductJsonConverter.cs)
- [Common/Data/DataMonitor.cs](Common/Data/DataMonitor.cs)
- [Common/Data/FileFormat.cs](Common/Data/FileFormat.cs)
- [Common/Data/Fundamental/FineFundamental.cs](Common/Data/Fundamental/FineFundamental.cs)
- [Common/Data/SubscriptionDataSource.cs](Common/Data/SubscriptionDataSource.cs)
- [Common/Data/UniverseSelection/CoarseFundamental.cs](Common/Data/UniverseSelection/CoarseFundamental.cs)
- [Common/Data/UniverseSelection/FuncUniverse.cs](Common/Data/UniverseSelection/FuncUniverse.cs)
- [Common/Data/UniverseSelection/FuturesChainUniverse.cs](Common/Data/UniverseSelection/FuturesChainUniverse.cs)
- [Common/Data/UniverseSelection/OptionChainUniverse.cs](Common/Data/UniverseSelection/OptionChainUniverse.cs)
- [Common/Data/UniverseSelection/Universe.cs](Common/Data/UniverseSelection/Universe.cs)
- [Common/Data/UniverseSelection/UserDefinedUniverse.cs](Common/Data/UniverseSelection/UserDefinedUniverse.cs)
- [Common/DataMonitorReport.cs](Common/DataMonitorReport.cs)
- [Common/Interfaces/DataProviderDataFetchedEventArgs.cs](Common/Interfaces/DataProviderDataFetchedEventArgs.cs)
- [Common/Interfaces/IDataMonitor.cs](Common/Interfaces/IDataMonitor.cs)
- [Common/Interfaces/IDataProvider.cs](Common/Interfaces/IDataProvider.cs)
- [Common/Interfaces/IStreamReader.cs](Common/Interfaces/IStreamReader.cs)
- [Dockerfile](Dockerfile)
- [Engine/DataFeeds/BaseDataExchange.cs](Engine/DataFeeds/BaseDataExchange.cs)
- [Engine/DataFeeds/BaseSubscriptionDataSourceReader.cs](Engine/DataFeeds/BaseSubscriptionDataSourceReader.cs)
- [Engine/DataFeeds/CollectionSubscriptionDataSourceReader.cs](Engine/DataFeeds/CollectionSubscriptionDataSourceReader.cs)
- [Engine/DataFeeds/CompositeDataProvider.cs](Engine/DataFeeds/CompositeDataProvider.cs)
- [Engine/DataFeeds/DefaultDataProvider.cs](Engine/DataFeeds/DefaultDataProvider.cs)
- [Engine/DataFeeds/Enumerators/EnqueueableEnumerator.cs](Engine/DataFeeds/Enumerators/EnqueueableEnumerator.cs)
- [Engine/DataFeeds/Enumerators/Factories/BaseDataCollectionSubscriptionEnumeratorFactory.cs](Engine/DataFeeds/Enumerators/Factories/BaseDataCollectionSubscriptionEnumeratorFactory.cs)
- [Engine/DataFeeds/Enumerators/Factories/LiveCustomDataSubscriptionEnumeratorFactory.cs](Engine/DataFeeds/Enumerators/Factories/LiveCustomDataSubscriptionEnumeratorFactory.cs)
- [Engine/DataFeeds/Enumerators/SubscriptionDataEnumerator.cs](Engine/DataFeeds/Enumerators/SubscriptionDataEnumerator.cs)
- [Engine/DataFeeds/FileSystemDataFeed.cs](Engine/DataFeeds/FileSystemDataFeed.cs)
- [Engine/DataFeeds/IDataFeed.cs](Engine/DataFeeds/IDataFeed.cs)
- [Engine/DataFeeds/IndexSubscriptionDataSourceReader.cs](Engine/DataFeeds/IndexSubscriptionDataSourceReader.cs)
- [Engine/DataFeeds/LiveTradingDataFeed.cs](Engine/DataFeeds/LiveTradingDataFeed.cs)
- [Engine/DataFeeds/SubscriptionDataReader.cs](Engine/DataFeeds/SubscriptionDataReader.cs)
- [Engine/DataFeeds/SubscriptionDataSourceReader.cs](Engine/DataFeeds/SubscriptionDataSourceReader.cs)
- [Engine/DataFeeds/SubscriptionUtils.cs](Engine/DataFeeds/SubscriptionUtils.cs)
- [Engine/DataFeeds/TextSubscriptionDataSourceReader.cs](Engine/DataFeeds/TextSubscriptionDataSourceReader.cs)
- [Engine/DataFeeds/Transport/LocalFileSubscriptionStreamReader.cs](Engine/DataFeeds/Transport/LocalFileSubscriptionStreamReader.cs)
- [Engine/DataFeeds/Transport/RemoteFileSubscriptionStreamReader.cs](Engine/DataFeeds/Transport/RemoteFileSubscriptionStreamReader.cs)
- [Engine/DataFeeds/Transport/RestSubscriptionStreamReader.cs](Engine/DataFeeds/Transport/RestSubscriptionStreamReader.cs)
- [Engine/DataFeeds/UniverseSelection.cs](Engine/DataFeeds/UniverseSelection.cs)
- [Engine/DataFeeds/WorkScheduling/BaseWorkScheduler.cs](Engine/DataFeeds/WorkScheduling/BaseWorkScheduler.cs)
- [Engine/DataFeeds/WorkScheduling/WeightedWorkQueue.cs](Engine/DataFeeds/WorkScheduling/WeightedWorkQueue.cs)
- [Engine/DataFeeds/WorkScheduling/WeightedWorkScheduler.cs](Engine/DataFeeds/WorkScheduling/WeightedWorkScheduler.cs)
- [Engine/DataFeeds/WorkScheduling/WorkItem.cs](Engine/DataFeeds/WorkScheduling/WorkItem.cs)
- [Engine/DataFeeds/ZipEntryNameSubscriptionDataSourceReader.cs](Engine/DataFeeds/ZipEntryNameSubscriptionDataSourceReader.cs)
- [Engine/HistoricalData/BrokerageHistoryProvider.cs](Engine/HistoricalData/BrokerageHistoryProvider.cs)
- [Engine/HistoricalData/SineHistoryProvider.cs](Engine/HistoricalData/SineHistoryProvider.cs)
- [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs](Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs)
- [Engine/HistoricalData/SynchronizingHistoryProvider.cs](Engine/HistoricalData/SynchronizingHistoryProvider.cs)
- [Engine/Results/ResultHandlerInitializeParameters.cs](Engine/Results/ResultHandlerInitializeParameters.cs)
- [QuantConnect.Lean.sln](QuantConnect.Lean.sln)
- [Tests/Common/Data/DataMonitorTests.cs](Tests/Common/Data/DataMonitorTests.cs)
- [Tests/Common/Data/SubscriptionDataSourceTests.cs](Tests/Common/Data/SubscriptionDataSourceTests.cs)
- [Tests/Engine/DataFeeds/BaseDataCollectionAggregatorReaderTests.cs](Tests/Engine/DataFeeds/BaseDataCollectionAggregatorReaderTests.cs)
- [Tests/Engine/DataFeeds/BaseDataExchangeTests.cs](Tests/Engine/DataFeeds/BaseDataExchangeTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/EnqueableEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/EnqueableEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/Factories/BaseDataCollectionSubscriptionEnumeratorFactoryTests.cs](Tests/Engine/DataFeeds/Enumerators/Factories/BaseDataCollectionSubscriptionEnumeratorFactoryTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/Factories/LiveCustomDataSubscriptionEnumeratorFactoryTests.cs](Tests/Engine/DataFeeds/Enumerators/Factories/LiveCustomDataSubscriptionEnumeratorFactoryTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/SubscriptionDataEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/SubscriptionDataEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs](Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs)
- [Tests/Engine/DataFeeds/SubscriptionUtilsTests.cs](Tests/Engine/DataFeeds/SubscriptionUtilsTests.cs)
- [Tests/Engine/DataFeeds/TextSubscriptionDataSourceReaderTests.cs](Tests/Engine/DataFeeds/TextSubscriptionDataSourceReaderTests.cs)
- [Tests/Engine/DataFeeds/Transport/RemoteFileSubscriptionStreamReaderTests.cs](Tests/Engine/DataFeeds/Transport/RemoteFileSubscriptionStreamReaderTests.cs)
- [Tests/Python/PythonDataTests.cs](Tests/Python/PythonDataTests.cs)
- [ci_build_stubs.sh](ci_build_stubs.sh)

</details>



## Purpose and Scope

The Data Feed Architecture provides the core infrastructure for delivering market data to LEAN algorithms during both backtesting and live trading. This document details the `IDataFeed` interface, its primary implementations (`FileSystemDataFeed` for backtesting and `LiveTradingDataFeed` for live/real-time feeds), `IDataQueueHandler` integration, data providers, caching providers, and `BaseDataExchange` for custom data handling.

For information about specific data types and formats, see [Data Types and Formats](#4.2). For universe selection mechanisms, see [Universe Selection](#4.3). For subscription synchronization and time slice creation, see [Subscription Management](#4.5).

---

## Core Architecture

The data feed subsystem revolves around the `IDataFeed` interface, which manages data lifecycle operations, subscriptions, and event stream distribution.

### IDataFeed Interface

The `IDataFeed` interface defines the core contract for data delivery implementations:

| Method / Property | Type | Description |
|---|---|---|
| `Initialize()` | Method | Sets up the data feed with algorithm, packet job, result handler, providers, and subscription managers. |
| `CreateSubscription()` | Method | Creates a new `Subscription` for a given security or universe request. |
| `RemoveSubscription()` | Method | Removes an existing subscription from the active stream collection. |
| `Exit()` | Method | Gracefully shuts down active threads and data providers. |
| `IsActive` | Property | Boolean flag indicating whether the data feed is actively running. |

Sources: [Engine/DataFeeds/IDataFeed.cs:29-69]()

### Component Relationships and Code Mapping

The following diagram maps the logical data feed system components directly to their code entities and file locations.

**Data Feed System Map**
```mermaid
graph TB
    subgraph "Interface_Space"
        IDataFeed["IDataFeed<br/>(Engine/DataFeeds/IDataFeed.cs)"]
    end

    subgraph "Implementation_Space"
        FileSystemDataFeed["FileSystemDataFeed<br/>(Engine/DataFeeds/FileSystemDataFeed.cs)"]
        LiveTradingDataFeed["LiveTradingDataFeed<br/>(Engine/DataFeeds/LiveTradingDataFeed.cs)"]
    end
    
    subgraph "Data_Acquisition"
        SubscriptionDataReader["SubscriptionDataReader<br/>(Engine/DataFeeds/SubscriptionDataReader.cs)"]
        IDataQueueHandler["IDataQueueHandler<br/>(QuantConnect/Interfaces/IDataQueueHandler.cs)"]
        BaseDataExchange["BaseDataExchange<br/>(Engine/DataFeeds/BaseDataExchange.cs)"]
        IDataProvider["IDataProvider<br/>(QuantConnect/Interfaces/IDataProvider.cs)"]
        IDataCacheProvider["IDataCacheProvider<br/>(QuantConnect/Interfaces/IDataCacheProvider.cs)"]
    end
    
    subgraph "Data_Entities"
        Subscription["Subscription<br/>(Engine/DataFeeds/Subscription.cs)"]
        SubscriptionRequest["SubscriptionRequest<br/>(QuantConnect/Data/UniverseSelection/SubscriptionRequest.cs)"]
    end
    
    IDataFeed --> FileSystemDataFeed
    IDataFeed --> LiveTradingDataFeed
    
    FileSystemDataFeed --> SubscriptionDataReader
    FileSystemDataFeed --> IDataCacheProvider
    FileSystemDataFeed --> Subscription
    
    LiveTradingDataFeed --> IDataQueueHandler
    LiveTradingDataFeed --> BaseDataExchange
    LiveTradingDataFeed --> SubscriptionDataReader
    LiveTradingDataFeed --> Subscription
    
    IDataCacheProvider --> IDataProvider
    SubscriptionRequest --> Subscription
```

Sources: [Engine/DataFeeds/IDataFeed.cs:29-41](), [Engine/DataFeeds/FileSystemDataFeed.cs:40-48](), [Engine/DataFeeds/LiveTradingDataFeed.cs:41-56](), [Engine/DataFeeds/SubscriptionDataReader.cs:39-42]()

---

## FileSystemDataFeed (Backtesting)

The `FileSystemDataFeed` reads historical files directly from disk via local data providers.

### Initialization and Caching

During initialization, `FileSystemDataFeed` wires up auxiliary data providers, map files, factor files, and caching infrastructure.

**FileSystemDataFeed Initialization Flow**
```mermaid
graph LR
    Init["FileSystemDataFeed.Initialize()"]
    Cache["ZipDataCacheProvider"]
    Factory["SubscriptionDataReaderSubscriptionEnumeratorFactory"]
    Provider["IDataProvider"]
    
    Init --> Cache
    Init --> Factory
    Cache --> Provider
    Factory --> Cache
```

- **Caching**: It utilizes `ZipDataCacheProvider` wrapping an `IDataProvider` to cache decompressed zip entries and file handles efficiently.
- **Enumerators**: It configures `SubscriptionDataReaderSubscriptionEnumeratorFactory` to generate file-based subscription enumerators.

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:61-89]()

### Subscription Creation and Warmup

When `CreateSubscription()` is invoked, it checks if the algorithm is warming up (`_algorithm.IsWarmingUp`). If so, it establishes a shorter pivot time and adjusted resolution using `algorithm.Settings.WarmupResolution` before building the history/warmup enumerator.

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:115-166]()

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:61-166]()

---

## LiveTradingDataFeed (Real-Time Trading)

`LiveTradingDataFeed` inherits from `FileSystemDataFeed` to handle live data ingestion, live streaming subscriptions, and custom real-time data sources.

### Architecture Overview

**Live Data Acquisition Architecture**
```mermaid
graph TB
    LiveFeed["LiveTradingDataFeed.Initialize()"]
    
    subgraph "Live Providers"
        DQH["IDataQueueHandler<br/>(_dataQueueHandler)"]
        Custom["BaseDataExchange<br/>(_customExchange)"]
        Cache["FileSystemDataFeed<br/>(Warmup/History)"]
    end
    
    subgraph "Enumerators and Pipelines"
        LiveSub["LiveSubscriptionEnumerator"]
        LiveFFwd["LiveFillForwardEnumerator"]
        Frontier["FrontierAwareEnumerator"]
    end
    
    LiveFeed --> DQH
    LiveFeed --> Custom
    LiveFeed --> Cache
    
    DQH --> LiveSub
    LiveSub --> LiveFFwd
    LiveFFwd --> Frontier
    Frontier --> Algorithm["AlgorithmManager.Run"]
```

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:75-111](), [Engine/DataFeeds/LiveTradingDataFeed.cs:203-296]()

### Data Queue Handler (`IDataQueueHandler`)

Live trading relies heavily on `IDataQueueHandler` implementations (such as brokerage WebSocket or queue clients). `LiveTradingDataFeed` calls `GetDataQueueHandler()` during initialization, injects the live job packet via `SetJob()`, and routes subscriptions through `UnsubscribeWithMapping()` or active data channels.

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:53-53](), [Engine/DataFeeds/LiveTradingDataFeed.cs:101-102](), [Engine/DataFeeds/LiveTradingDataFeed.cs:151-153]()

### BaseDataExchange for Custom Data

For custom data streams that do not originate from the standard `IDataQueueHandler`, `LiveTradingDataFeed` initializes a `BaseDataExchange` instance (`_customExchange`). This custom exchange runs concurrently, continuously polling or receiving custom data points and feeding them into the algorithm's data pipeline.

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:54-54](), [Engine/DataFeeds/LiveTradingDataFeed.cs:98-98](), [Engine/DataFeeds/LiveTradingDataFeed.cs:104-105]()

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:41-110]()

---

## Data Providers and Caching

LEAN decouples file retrieval and storage through provider interfaces:

- **`IDataProvider`**: Fetches raw byte streams or files from local storage, cloud storage, or remote servers.
- **`IDataCacheProvider`**: Caches data across requests. `ZipDataCacheProvider` is the standard implementation used by `FileSystemDataFeed` to cache zip contents and prevent redundant disk reads.
- **`SubscriptionDataReader`**: Wraps the data source reading pipeline, unpacking zip/csv files and applying map files and factor files via `IMapFileProvider` and `IFactorFileProvider`.

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:48-48](), [Engine/DataFeeds/FileSystemDataFeed.cs:78-85](), [Engine/DataFeeds/SubscriptionDataReader.cs:39-48]()

---

## Summary of Key Classes

| Class / Interface | Namespace | Role in Data Feed Architecture |
|---|---|---|
| `IDataFeed` | `QuantConnect.Lean.Engine.DataFeeds` | Base interface defining initialization, subscription management, and teardown. |
| `FileSystemDataFeed` | `QuantConnect.Lean.Engine.DataFeeds` | Disk-based data reader optimized for fast backtesting and warmup. |
| `LiveTradingDataFeed` | `QuantConnect.Lean.Engine.DataFeeds` | Real-time data feed combining streaming queues, custom exchanges, and file warmup. |
| `IDataQueueHandler` | `QuantConnect.Interfaces` | Brokerage-agnostic interface for streaming live ticks and bars. |
| `BaseDataExchange` | `QuantConnect.Lean.Engine.DataFeeds` | Asynchronous exchange loop for processing custom and alternative data. |
| `SubscriptionDataReader` | `QuantConnect.Lean.Engine.DataFeeds` | Parses files/streams into `BaseData` instances using `SubscriptionDataConfig`. |

Sources: [Engine/DataFeeds/IDataFeed.cs:29-41](), [Engine/DataFeeds/FileSystemDataFeed.cs:40-41](), [Engine/DataFeeds/LiveTradingDataFeed.cs:41-42](), [Engine/DataFeeds/SubscriptionDataReader.cs:39-40]()

---

# Page: Data Types and Formats

# Data Types and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/ScheduledQueuingAlgorithm.cs](Algorithm.CSharp/ScheduledQueuingAlgorithm.cs)
- [Algorithm.Python/ScheduledQueuingAlgorithm.py](Algorithm.Python/ScheduledQueuingAlgorithm.py)
- [Api/ApiUtils.cs](Api/ApiUtils.cs)
- [Common/Api/LiveAlgorithmSettings.cs](Common/Api/LiveAlgorithmSettings.cs)
- [Common/Data/Auxiliary/FactorFile.cs](Common/Data/Auxiliary/FactorFile.cs)
- [Common/Data/Auxiliary/FactorFileZipHelper.cs](Common/Data/Auxiliary/FactorFileZipHelper.cs)
- [Common/Data/Auxiliary/LocalDiskFactorFileProvider.cs](Common/Data/Auxiliary/LocalDiskFactorFileProvider.cs)
- [Common/Data/Auxiliary/LocalDiskMapFileProvider.cs](Common/Data/Auxiliary/LocalDiskMapFileProvider.cs)
- [Common/Data/Auxiliary/MapFile.cs](Common/Data/Auxiliary/MapFile.cs)
- [Common/Data/Auxiliary/MapFileResolver.cs](Common/Data/Auxiliary/MapFileResolver.cs)
- [Common/Data/Auxiliary/MapFileRow.cs](Common/Data/Auxiliary/MapFileRow.cs)
- [Common/Data/Auxiliary/MapFileZipHelper.cs](Common/Data/Auxiliary/MapFileZipHelper.cs)
- [Common/Data/BaseData.cs](Common/Data/BaseData.cs)
- [Common/Data/DiskDataCacheProvider.cs](Common/Data/DiskDataCacheProvider.cs)
- [Common/Data/DynamicData.cs](Common/Data/DynamicData.cs)
- [Common/Data/LeanDataWriter.cs](Common/Data/LeanDataWriter.cs)
- [Common/Data/Market/Bar.cs](Common/Data/Market/Bar.cs)
- [Common/Data/Market/DataDictionary.cs](Common/Data/Market/DataDictionary.cs)
- [Common/Data/Market/IBar.cs](Common/Data/Market/IBar.cs)
- [Common/Data/Market/QuoteBar.cs](Common/Data/Market/QuoteBar.cs)
- [Common/Data/Market/Tick.cs](Common/Data/Market/Tick.cs)
- [Common/Data/Market/TradeBar.cs](Common/Data/Market/TradeBar.cs)
- [Common/Data/Slice.cs](Common/Data/Slice.cs)
- [Common/Exceptions/AttributeErrorPythonExceptionInterpreter.cs](Common/Exceptions/AttributeErrorPythonExceptionInterpreter.cs)
- [Common/Exceptions/DllNotFoundPythonExceptionInterpreter.cs](Common/Exceptions/DllNotFoundPythonExceptionInterpreter.cs)
- [Common/Exceptions/IExceptionInterpreter.cs](Common/Exceptions/IExceptionInterpreter.cs)
- [Common/Exceptions/InvalidTokenPythonExceptionInterpreter.cs](Common/Exceptions/InvalidTokenPythonExceptionInterpreter.cs)
- [Common/Exceptions/KeyErrorPythonExceptionInterpreter.cs](Common/Exceptions/KeyErrorPythonExceptionInterpreter.cs)
- [Common/Exceptions/NoMethodMatchPythonExceptionInterpreter.cs](Common/Exceptions/NoMethodMatchPythonExceptionInterpreter.cs)
- [Common/Exceptions/ScheduledEventExceptionInterpreter.cs](Common/Exceptions/ScheduledEventExceptionInterpreter.cs)
- [Common/Exceptions/StackExceptionInterpreter.cs](Common/Exceptions/StackExceptionInterpreter.cs)
- [Common/Exceptions/UnsupportedOperandPythonExceptionInterpreter.cs](Common/Exceptions/UnsupportedOperandPythonExceptionInterpreter.cs)
- [Common/ExtendedDictionary.cs](Common/ExtendedDictionary.cs)
- [Common/FileExtension.cs](Common/FileExtension.cs)
- [Common/Globals.cs](Common/Globals.cs)
- [Common/Interfaces/IExtendedDictionary.cs](Common/Interfaces/IExtendedDictionary.cs)
- [Common/Interfaces/IFactorFileProvider.cs](Common/Interfaces/IFactorFileProvider.cs)
- [Common/Interfaces/IMapFileProvider.cs](Common/Interfaces/IMapFileProvider.cs)
- [Common/Messages/Messages.Exceptions.cs](Common/Messages/Messages.Exceptions.cs)
- [Common/Messages/Messages.QuantConnect.cs](Common/Messages/Messages.QuantConnect.cs)
- [Common/Messages/Messages.Securities.cs](Common/Messages/Messages.Securities.cs)
- [Common/Python/PythonData.cs](Common/Python/PythonData.cs)
- [Common/Util/KeyStringSynchronizer.cs](Common/Util/KeyStringSynchronizer.cs)
- [Common/Util/LeanData.cs](Common/Util/LeanData.cs)
- [Compression/Compression.cs](Compression/Compression.cs)
- [Data/equity/usa/map_files/fb.1.csv](Data/equity/usa/map_files/fb.1.csv)
- [Engine/DataFeeds/ApiDataProvider.cs](Engine/DataFeeds/ApiDataProvider.cs)
- [Engine/DataFeeds/BaseDownloaderDataProvider.cs](Engine/DataFeeds/BaseDownloaderDataProvider.cs)
- [Tests/Api/ApiTests.cs](Tests/Api/ApiTests.cs)
- [Tests/Common/Data/Auxiliary/FactorFileRowTests.cs](Tests/Common/Data/Auxiliary/FactorFileRowTests.cs)
- [Tests/Common/Data/Auxiliary/FactorFileTests.cs](Tests/Common/Data/Auxiliary/FactorFileTests.cs)
- [Tests/Common/Data/Auxiliary/LocalDiskFactorFileProviderTests.cs](Tests/Common/Data/Auxiliary/LocalDiskFactorFileProviderTests.cs)
- [Tests/Common/Data/Auxiliary/LocalDiskMapFileProviderTests.cs](Tests/Common/Data/Auxiliary/LocalDiskMapFileProviderTests.cs)
- [Tests/Common/Data/Auxiliary/MapFileTests.cs](Tests/Common/Data/Auxiliary/MapFileTests.cs)
- [Tests/Common/Data/DynamicDataTests.cs](Tests/Common/Data/DynamicDataTests.cs)
- [Tests/Common/Data/Market/BarTests.cs](Tests/Common/Data/Market/BarTests.cs)
- [Tests/Common/Data/Market/QuoteBarTests.cs](Tests/Common/Data/Market/QuoteBarTests.cs)
- [Tests/Common/Data/Market/TickTests.cs](Tests/Common/Data/Market/TickTests.cs)
- [Tests/Common/Data/SliceTests.cs](Tests/Common/Data/SliceTests.cs)
- [Tests/Common/Exceptions/AttributeErrorPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/AttributeErrorPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/FakeExceptionInterpreter.cs](Tests/Common/Exceptions/FakeExceptionInterpreter.cs)
- [Tests/Common/Exceptions/InvalidTokenPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/InvalidTokenPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/KeyErrorPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/KeyErrorPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/NoMethodMatchPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/NoMethodMatchPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/PythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/PythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/StackExceptionInterpreterTests.cs](Tests/Common/Exceptions/StackExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/UnsupportedOperandPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/UnsupportedOperandPythonExceptionInterpreterTests.cs)
- [Tests/Common/ExtendedDictionaryTests.cs](Tests/Common/ExtendedDictionaryTests.cs)
- [Tests/Common/Util/FileExtensionTests.cs](Tests/Common/Util/FileExtensionTests.cs)
- [Tests/Common/Util/KeyStringSynchronizerTests.cs](Tests/Common/Util/KeyStringSynchronizerTests.cs)
- [Tests/Common/Util/LeanDataTests.cs](Tests/Common/Util/LeanDataTests.cs)
- [Tests/Compression/CompressionTests.cs](Tests/Compression/CompressionTests.cs)
- [Tests/Engine/DataCacheProviders/DataCacheProviderTests.cs](Tests/Engine/DataCacheProviders/DataCacheProviderTests.cs)
- [Tests/Engine/DataFeeds/Auxiliary/MapFileResolverTests.cs](Tests/Engine/DataFeeds/Auxiliary/MapFileResolverTests.cs)
- [Tests/Engine/DataProviders/ApiDataProviderTests.cs](Tests/Engine/DataProviders/ApiDataProviderTests.cs)
- [Tests/RegressionAlgorithms/Test_PythonExceptionInterpreter.py](Tests/RegressionAlgorithms/Test_PythonExceptionInterpreter.py)
- [Tests/TestData/multizip.zip](Tests/TestData/multizip.zip)
- [Tests/ToolBox/LeanDataWriterTests.cs](Tests/ToolBox/LeanDataWriterTests.cs)
- [ToolBox/FactorFileGenerator.cs](ToolBox/FactorFileGenerator.cs)

</details>



This page covers the core data structures and serialization formats used throughout the LEAN algorithmic trading engine for market data representation, storage, and transmission. It details the hierarchy of data types from individual ticks to aggregated bars, the CSV and binary formats used for persistence, compression utilities, and price scaling mechanics.

For information about data feeds and subscription management, see [Subscription Management](#4.5). For details about data storage conventions and file organization, see [ToolBox and Data Downloader](#7.5).

## Core Data Type Hierarchy

LEAN uses an object-oriented hierarchy for representing different types of market data, all inheriting from the abstract `BaseData` class (`[Common/Data/BaseData.cs:33-40]()`).

### BaseData Foundation

The `BaseData` class defines properties common to all market data objects, such as `Symbol`, `Time`, `EndTime`, `Value`, and `DataType` (`[Common/Data/BaseData.cs:40-123]()`). It implements a factory pattern where derived classes override `Reader()` to parse custom formats (`[Common/Data/BaseData.cs:140-160]`).

**BaseData Class Hierarchy**
```mermaid
classDiagram
    class BaseData {
        <<abstract>>
        +Symbol Symbol
        +DateTime Time
        +DateTime EndTime
        +decimal Value
        +MarketDataType DataType
        +bool IsFillForward
        +Reader(SubscriptionDataConfig config, string line, DateTime date, bool isLiveMode)* BaseData
        +Clone()* BaseData
    }
    
    class Tick {
        +TickType TickType
        +decimal Quantity
        +string ExchangeCode
        +string SaleCondition
        +bool Suspicious
        +decimal BidPrice
        +decimal AskPrice
        +decimal BidSize
        +decimal AskSize
        +decimal LastPrice
    }
    
    class TradeBar {
        +decimal Open
        +decimal High
        +decimal Low
        +decimal Close
        +decimal Volume
        +TimeSpan Period
    }
    
    class QuoteBar {
        +Bar Bid
        +Bar Ask
        +decimal LastBidSize
        +decimal LastAskSize
        +TimeSpan Period
    }
    
    class OpenInterest {
        +decimal Value
    }
    
    BaseData <|-- Tick
    BaseData <|-- TradeBar
    BaseData <|-- QuoteBar
    Tick <|-- OpenInterest
    
    class IBaseDataBar {
        <<interface>>
        +decimal Open
        +decimal High
        +decimal Low
        +decimal Close
    }
    
    IBaseDataBar <|.. TradeBar
    IBaseDataBar <|.. QuoteBar
```

Sources: [Common/Data/BaseData.cs:33-123](), [Common/Data/Market/Tick.cs:32-170](), [Common/Data/Market/TradeBar.cs:32-120](), [Common/Data/Market/QuoteBar.cs:32-208]()

### Data Type Characteristics

| Data Type | Purpose | Key Properties | Source Class |
|-----------|---------|----------------|--------------|
| `Tick` | Individual trade or quote events | `Price`, `Quantity`, `BidPrice`, `AskPrice`, `TickType` | `[Common/Data/Market/Tick.cs:34]()` |
| `TradeBar` | Aggregated trade data (OHLCV) | `Open`, `High`, `Low`, `Close`, `Volume`, `Period` | `[Common/Data/Market/TradeBar.cs:33]()` |
| `QuoteBar` | Aggregated quote data (Bid/Ask OHLC) | `Bid`, `Ask`, `LastBidSize`, `LastAskSize`, `Period` | `[Common/Data/Market/QuoteBar.cs:33]()` |
| `OpenInterest` | Derivative contract open interest | `Value` (number of open contracts) | `[Common/Data/Market/Tick.cs:33]()` |

Sources: [Common/Data/Market/Tick.cs:32-50](), [Common/Data/Market/TradeBar.cs:32-50](), [Common/Data/Market/QuoteBar.cs:32-60]()

## Data Serialization Formats

LEAN supports CSV text files, Protocol Buffers binary format, and archive compression.

### CSV Format and LeanData Serialization

The `LeanData` utility class (`[Common/Util/LeanData.cs:39]`) converts `IBaseData` instances into CSV lines matching LEAN's storage standards via `LeanData.GenerateLine()` (`[Common/Util/LeanData.cs:60]`):

**Data Serialization Workflow**
```mermaid
flowchart TD
    GenerateLine["LeanData.GenerateLine(IBaseData data, SecurityType securityType, Resolution resolution)"] --> CheckSec{"securityType"}
    
    CheckSec -->|Equity| EquityRes{"resolution"}
    CheckSec -->|Crypto| CryptoRes{"resolution"}
    
    EquityRes -->|Tick| WriteEquityTick["ToCsv(ms, Scale(price), qty, exchange, condition, suspicious)"]
    EquityRes -->|Minute/Second| WriteEquityBar["ToCsv(ms, Scale(open), Scale(high), Scale(low), Scale(close), volume)"]
    EquityRes -->|Hour/Daily| WriteEquityDaily["ToCsv(longTime, Scale(open), Scale(high), Scale(low), Scale(close), volume)"]
```

Sources: [Common/Util/LeanData.cs:39-146]()

### Protobuf Binary Serialization

For high-performance transmission and caching, LEAN uses Protocol Buffers (`ProtoContract` and `ProtoMember` annotations) across `BaseData`, `Tick`, `TradeBar`, and `QuoteBar` (`[Common/Data/BaseData.cs:33-40]`, `[Common/Data/Market/Tick.cs:32]`, `[Common/Data/Market/TradeBar.cs:32]`).

Sources: [Common/Data/BaseData.cs:33-40](), [Common/Data/Market/Tick.cs:32-40](), [Common/Data/Market/TradeBar.cs:32-40]()

### Compression Management

The `Compression` static class (`[Compression/Compression.cs:39]`) handles opening, extracting, and creating zip, tar, and gzip files (`ZipData`, `Unzip`, `ZipBytes`) as LEAN's historical data library is stored locally in compressed zip archives (`[Compression/Compression.cs:38-167]`).

Sources: [Compression/Compression.cs:39-167]()

## Data File Organization and Naming

LEAN stores data in a structured directory hierarchy under the root data folder:
- **Intraday Data (Tick, Second, Minute)**: Stored in folder paths structured by security type, market, resolution, symbol, and date (e.g., `data/equity/usa/minute/spy/20131008_trade.zip`).
- **Daily / Hour Data**: Stored as single zip archives per symbol (e.g., `data/equity/usa/daily/spy.zip`).

Sources: [Common/Util/LeanData.cs:530-593](), [Tests/Compression/CompressionTests.cs:33-36]()

## Data Parsing and Price Scaling

### CSV Line Parsing

Each data type implements reader methods to deserialize lines from data source streams or files. For instance, `TradeBar` and `QuoteBar` parse CSV strings using index-based slicing and formatting (`[Common/Data/Market/TradeBar.cs:188]`, `[Common/Data/Market/QuoteBar.cs:331]`).

Sources: [Common/Data/BaseData.cs:148-160](), [Common/Data/Market/TradeBar.cs:188-249]()

### Price Scaling

To maintain integer precision when storing equity and option prices on disk, LEAN multiplies prices by a scale factor of `10000` (`[Common/Data/Market/TradeBar.cs:36]`, `[Common/Data/Market/QuoteBar.cs:36]`). When loading data, or when adjusting for corporate actions (splits and dividends), `FactorFile` (`[Common/Data/Auxiliary/FactorFile.cs:29]`) applies price scaling factors to normalize historical series (`[Common/Data/Auxiliary/FactorFile.cs:95-100]`).

Sources: [Common/Data/Market/TradeBar.cs:36-37](), [Common/Data/Market/QuoteBar.cs:36-37](), [Common/Data/Auxiliary/FactorFile.cs:29-100]()

## Slice and DataDictionary

At each simulation time step, data packets are organized into a `Slice` object (`[Common/Data/Slice.cs:33]`), which extends `ExtendedDictionary<Symbol, dynamic>` and provides typed accessors for `TradeBars`, `QuoteBars`, `Ticks`, `OptionChains`, `FuturesChains`, and auxiliary data (`Splits`, `Dividends`, `Delistings`). Underlying symbol-keyed collections use `DataDictionary<T>` (`[Common/Data/Market/DataDictionary.cs:29]`).

**Slice Data Organization**
```mermaid
classDiagram
    class Slice {
        +DateTime Time
        +DateTime UtcTime
        +bool HasData
        +TradeBars Bars
        +QuoteBars QuoteBars
        +Ticks Ticks
        +OptionChains OptionChains
        +FuturesChains FuturesChains
        +Splits Splits
        +Dividends Dividends
        +Delistings Delistings
        +TryGet(Symbol symbol, out T data) bool
    }
    
    class DataDictionary {
        +DateTime Time
        +GetValue(Symbol key) T
        +Keys ICollection~Symbol~
        +Values ICollection~T~
    }
    
    Slice --> DataDictionary : contains collections
```

Sources: [Common/Data/Slice.cs:33-169](), [Common/Data/Market/DataDictionary.cs:25-45]()

---

# Page: Universe Selection

# Universe Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/BasicTemplateFuturesFrameworkAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesFrameworkAlgorithm.cs)
- [Algorithm.CSharp/ConstituentsQC500GeneratorAlgorithm.cs](Algorithm.CSharp/ConstituentsQC500GeneratorAlgorithm.cs)
- [Algorithm.CSharp/DelistedEquityCashAccountSettlementRegressionAlgorithm.cs](Algorithm.CSharp/DelistedEquityCashAccountSettlementRegressionAlgorithm.cs)
- [Algorithm.CSharp/DelistedEquityFromRemovedUniverseCashAccountSettlementRegressionAlgorithm.cs](Algorithm.CSharp/DelistedEquityFromRemovedUniverseCashAccountSettlementRegressionAlgorithm.cs)
- [Algorithm.CSharp/DelistedEquityInMultipleUniversesCashAccountSettlementRegressionAlgorithm.cs](Algorithm.CSharp/DelistedEquityInMultipleUniversesCashAccountSettlementRegressionAlgorithm.cs)
- [Algorithm.CSharp/DelistedEquitySoldOnWarningCashAccountSettlementRegressionAlgorithm.cs](Algorithm.CSharp/DelistedEquitySoldOnWarningCashAccountSettlementRegressionAlgorithm.cs)
- [Algorithm.CSharp/DelistingEventsAlgorithm.cs](Algorithm.CSharp/DelistingEventsAlgorithm.cs)
- [Algorithm.CSharp/EmaCrossUniverseSelectionFrameworkAlgorithm.cs](Algorithm.CSharp/EmaCrossUniverseSelectionFrameworkAlgorithm.cs)
- [Algorithm.CSharp/HourReverseSplitRegressionAlgorithm.cs](Algorithm.CSharp/HourReverseSplitRegressionAlgorithm.cs)
- [Algorithm.CSharp/HourSplitRegressionAlgorithm.cs](Algorithm.CSharp/HourSplitRegressionAlgorithm.cs)
- [Algorithm.CSharp/ParameterizedAlgorithm.cs](Algorithm.CSharp/ParameterizedAlgorithm.cs)
- [Algorithm.CSharp/RegressionAlgorithm.cs](Algorithm.CSharp/RegressionAlgorithm.cs)
- [Algorithm.CSharp/UniverseSelectionRegressionAlgorithm.cs](Algorithm.CSharp/UniverseSelectionRegressionAlgorithm.cs)
- [Algorithm.CSharp/UserDefinedUniverseResolutionChangeRegressionAlgorithm.cs](Algorithm.CSharp/UserDefinedUniverseResolutionChangeRegressionAlgorithm.cs)
- [Algorithm.CSharp/WeeklyUniverseSelectionRegressionAlgorithm.cs](Algorithm.CSharp/WeeklyUniverseSelectionRegressionAlgorithm.cs)
- [Algorithm.Framework/Selection/EmaCrossUniverseSelectionModel.cs](Algorithm.Framework/Selection/EmaCrossUniverseSelectionModel.cs)
- [Algorithm.Framework/Selection/EmaCrossUniverseSelectionModel.py](Algorithm.Framework/Selection/EmaCrossUniverseSelectionModel.py)
- [Algorithm.Framework/Selection/FundamentalUniverseSelectionModel.py](Algorithm.Framework/Selection/FundamentalUniverseSelectionModel.py)
- [Algorithm.Framework/Selection/FutureUniverseSelectionModel.cs](Algorithm.Framework/Selection/FutureUniverseSelectionModel.cs)
- [Algorithm.Framework/Selection/FutureUniverseSelectionModel.py](Algorithm.Framework/Selection/FutureUniverseSelectionModel.py)
- [Algorithm.Framework/Selection/OptionUniverseSelectionModel.cs](Algorithm.Framework/Selection/OptionUniverseSelectionModel.cs)
- [Algorithm.Framework/Selection/OptionUniverseSelectionModel.py](Algorithm.Framework/Selection/OptionUniverseSelectionModel.py)
- [Algorithm.Framework/Selection/QC500UniverseSelectionModel.cs](Algorithm.Framework/Selection/QC500UniverseSelectionModel.cs)
- [Algorithm.Framework/Selection/QC500UniverseSelectionModel.py](Algorithm.Framework/Selection/QC500UniverseSelectionModel.py)
- [Algorithm.Python/BasicTemplateFuturesFrameworkAlgorithm.py](Algorithm.Python/BasicTemplateFuturesFrameworkAlgorithm.py)
- [Algorithm.Python/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.py](Algorithm.Python/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.py)
- [Algorithm.Python/CompositeAlphaModelFrameworkAlgorithm.py](Algorithm.Python/CompositeAlphaModelFrameworkAlgorithm.py)
- [Algorithm.Python/ConstituentsQC500GeneratorAlgorithm.py](Algorithm.Python/ConstituentsQC500GeneratorAlgorithm.py)
- [Algorithm.Python/EmaCrossUniverseSelectionFrameworkAlgorithm.py](Algorithm.Python/EmaCrossUniverseSelectionFrameworkAlgorithm.py)
- [Algorithm.Python/StandardDeviationExecutionModelRegressionAlgorithm.py](Algorithm.Python/StandardDeviationExecutionModelRegressionAlgorithm.py)
- [Algorithm.Python/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.py](Algorithm.Python/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.py)
- [Algorithm.Python/WarmupAlgorithm.py](Algorithm.Python/WarmupAlgorithm.py)
- [Algorithm.Python/WarmupHistoryAlgorithm.py](Algorithm.Python/WarmupHistoryAlgorithm.py)
- [Algorithm.Python/WeeklyUniverseSelectionRegressionAlgorithm.py](Algorithm.Python/WeeklyUniverseSelectionRegressionAlgorithm.py)
- [Algorithm.Python/ZeroedBenchmarkRegressionAlgorithm.py](Algorithm.Python/ZeroedBenchmarkRegressionAlgorithm.py)
- [Algorithm/Selection/ManualUniverseSelectionModel.py](Algorithm/Selection/ManualUniverseSelectionModel.py)
- [Algorithm/Selection/UniverseSelectionModel.py](Algorithm/Selection/UniverseSelectionModel.py)
- [Common/Data/Fundamental/Generated/BalanceSheet.cs](Common/Data/Fundamental/Generated/BalanceSheet.cs)
- [Common/Data/Fundamental/Generated/CashFlowStatement.cs](Common/Data/Fundamental/Generated/CashFlowStatement.cs)
- [Common/Data/Fundamental/Generated/CompanyReference.cs](Common/Data/Fundamental/Generated/CompanyReference.cs)
- [Common/Data/Fundamental/Generated/EarningRatios.cs](Common/Data/Fundamental/Generated/EarningRatios.cs)
- [Common/Data/Fundamental/Generated/EarningReports.cs](Common/Data/Fundamental/Generated/EarningReports.cs)
- [Common/Data/Fundamental/Generated/FinancialStatements.cs](Common/Data/Fundamental/Generated/FinancialStatements.cs)
- [Common/Data/Fundamental/Generated/FineFundamental.cs](Common/Data/Fundamental/Generated/FineFundamental.cs)
- [Common/Data/Fundamental/Generated/IncomeStatement.cs](Common/Data/Fundamental/Generated/IncomeStatement.cs)
- [Common/Data/Fundamental/Generated/OperationRatios.cs](Common/Data/Fundamental/Generated/OperationRatios.cs)
- [Common/Data/Fundamental/Generated/SecurityReference.cs](Common/Data/Fundamental/Generated/SecurityReference.cs)
- [Common/Data/Fundamental/Generated/ValuationRatios.cs](Common/Data/Fundamental/Generated/ValuationRatios.cs)
- [Engine/DataFeeds/PendingRemovalsManager.cs](Engine/DataFeeds/PendingRemovalsManager.cs)
- [Tests/Algorithm/Framework/Selection/QC500UniverseSelectionModelTests.cs](Tests/Algorithm/Framework/Selection/QC500UniverseSelectionModelTests.cs)
- [Tests/Engine/DataFeeds/PendingRemovalsManagerTests.cs](Tests/Engine/DataFeeds/PendingRemovalsManagerTests.cs)
- [Tests/Engine/DataFeeds/UniverseSelectionTests.cs](Tests/Engine/DataFeeds/UniverseSelectionTests.cs)
- [Tests/Engine/Results/BacktestingResultHandlerTests.cs](Tests/Engine/Results/BacktestingResultHandlerTests.cs)

</details>



Universe Selection manages the dynamic addition and removal of securities in LEAN algorithms. The `UniverseSelection` class coordinates the workflow of applying user-defined selection criteria, managing pending additions/removals, and ensuring required currency conversion subscriptions exist.

For details on data feeds, see page 4.1. For historical data access, see page 2.6.

## Overview

The `UniverseSelection` class executes the following workflow:

1. Receives universe data from the data feed.
2. Calls `Universe.PerformSelection()` to execute user selection logic.
3. Compares new selections with existing members.
4. Manages pending security additions and removals.
5. Creates/removes data subscriptions via `IDataFeedSubscriptionManager`.
6. Ensures currency conversion feeds exist via `EnsureCurrencyDataFeeds()`.
7. Returns `SecurityChanges` to the algorithm.

### Universe Selection Architecture

```mermaid
flowchart TD
    subgraph AlgorithmLayer ["Algorithm Layer"]
        QCAlgo["QCAlgorithm"]
        UniverseManager["UniverseManager"]
        Universe["Universe instances"]
    end

    subgraph SelectionEngine ["UniverseSelection Engine"]
        UnivSelection["UniverseSelection"]
        PendingAdds["_pendingSecurityAdditions<br/>Dictionary&lt;DateTime, Dictionary&lt;Symbol, Security&gt;&gt;"]
        PendingRem["_pendingRemovalsManager<br/>PendingRemovalsManager"]
        CurrencyMgr["_currencySubscriptionDataConfigManager<br/>CurrencySubscriptionDataConfigManager"]
        InternalSubs["_internalSubscriptionManager<br/>InternalSubscriptionManager"]
    end

    subgraph DataSystem ["Data System"]
        DataMgr["_dataManager<br/>IDataFeedSubscriptionManager"]
        DataFeed["IDataFeed"]
    end

    QCAlgo --> UniverseManager
    UniverseManager --> Universe
    DataFeed -->|"Universe data"| UnivSelection
    UnivSelection -->|"ApplyUniverseSelection"| Universe
    Universe -->|"Selected symbols"| UnivSelection
    UnivSelection --> PendingAdds
    UnivSelection --> PendingRem
    UnivSelection --> CurrencyMgr
    UnivSelection --> InternalSubs
    UnivSelection --> DataMgr
    DataMgr -->|"AddSubscription/RemoveSubscription"| DataFeed
```
Sources: 
- [Engine/DataFeeds/UniverseSelection.cs:33-93]()
- [Engine/DataFeeds/UniverseSelection.cs:95-318]()

## Key Classes and Components

### UniverseSelection Class

The `UniverseSelection` class [Engine/DataFeeds/UniverseSelection.cs:33]() is the engine that applies universe selection. It maintains:

| Member | Type | Purpose |
|--------|------|---------|
| `_pendingSecurityAdditions` | `Dictionary<DateTime, Dictionary<Symbol, Security>>` | Tracks securities pending addition, keyed by frontier time [Engine/DataFeeds/UniverseSelection.cs:38]() |
| `_pendingRemovalsManager` | `PendingRemovalsManager` | Manages securities pending removal, enforces minimum time in universe [Engine/DataFeeds/UniverseSelection.cs:39]() |
| `_currencySubscriptionDataConfigManager` | `CurrencySubscriptionDataConfigManager` | Ensures currency conversion feeds exist for cross-currency positions [Engine/DataFeeds/UniverseSelection.cs:40]() |
| `_internalSubscriptionManager` | `InternalSubscriptionManager` | Manages internal subscriptions (e.g., for currency conversions) [Engine/DataFeeds/UniverseSelection.cs:41]() |
| `_dataManager` | `IDataFeedSubscriptionManager` | Interface to add/remove data subscriptions [Engine/DataFeeds/UniverseSelection.cs:35]() |

Sources:
- [Engine/DataFeeds/UniverseSelection.cs:33-44]()

### Universe Type Hierarchy and Code Mapping

```mermaid
classDiagram
    class Universe {
        <<abstract>>
        +ConcurrentDictionary~Symbol,Member~ Securities
        +HashSet~Symbol~ Selected
        +UniverseSettings UniverseSettings
        +IEnumerable~Symbol~ PerformSelection(DateTime, BaseDataCollection)
        +bool CanRemoveMember(DateTime, Security)
    }
    class UserDefinedUniverse {
        -Func~DateTime,IEnumerable~string~~ _selector
        +SelectSymbols(DateTime, BaseDataCollection)
    }
    class FineFundamentalFilteredUniverse {
        +Universe FineFundamentalUniverse
    }
    class OptionChainUniverse {
        +OptionFilterUniverse Filter
    }
    class FuturesChainUniverse {
        +Func~FutureFilterUniverse~ Filter
    }
    class QC500UniverseSelectionModel {
        +SelectCoarse()
        +SelectFine()
    }

    Universe <|-- UserDefinedUniverse
    Universe <|-- FineFundamentalFilteredUniverse
    Universe <|-- OptionChainUniverse
    Universe <|-- FuturesChainUniverse
    FineFundamentalFilteredUniverse <|-- QC500UniverseSelectionModel
```
Sources:
- [Engine/DataFeeds/UniverseSelection.cs:33-72]()
- [Algorithm.Framework/Selection/QC500UniverseSelectionModel.cs:29-165]()

## ApplyUniverseSelection Workflow

The `UniverseSelection.ApplyUniverseSelection()` method [Engine/DataFeeds/UniverseSelection.cs:101-318]() orchestrates the entire selection process:

### ApplyUniverseSelection Sequence

```mermaid
sequenceDiagram
    participant AM as AlgorithmManager
    participant US as UniverseSelection
    participant U as Universe
    participant PRM as PendingRemovalsManager
    participant DM as DataManager

    AM->>US: ApplyUniverseSelection(universe, dateTimeUtc, universeData)
    
    alt Fine Fundamental Universe
        US->>U: SelectSymbols(dateTimeUtc, universeData)
        Note over US: Filter for HasFundamentalData
        US->>U: FineFundamentalUniverse.PerformSelection()
    else Regular Universe
        US->>U: PerformSelection(dateTimeUtc, universeData)
    end
    
    U-->>US: Selected symbols (or Universe.Unchanged)
    
    alt Universe.Unchanged
        US->>PRM: CheckPendingRemovals(universe.Selected, universe)
        US->>US: RemoveSecurityFromUniverse()
        US-->>AM: SecurityChanges.None or removals only
    else New Selection
        Note over US: universe.Selected = selectSymbolsResult.ToHashSet()
        
        loop For each existing member
            alt Not in new selection && CanRemoveMember
                US->>PRM: TryRemoveMember(security, universe)
                US->>US: RemoveSecurityFromUniverse()
            end
        end
        
        loop For each new symbol
            alt Not already in universe
                US->>US: Create Security
                US->>DM: AddSubscription(request)
                Note over US: Add to _pendingSecurityAdditions[dateTimeUtc]
            end
        end
        
        US->>US: EnsureCurrencyDataFeeds()
        US-->>AM: SecurityChanges(additions, removals)
    end
```
Sources:
- [Engine/DataFeeds/UniverseSelection.cs:101-318]()

## Selection Logic and Universe.Unchanged

Universe selection logic is defined by the `Universe.PerformSelection()` method. This method can return:

1. **New symbol set**: Triggers addition/removal workflow.
2. **`Universe.Unchanged`**: Short-circuit optimization that skips symbol comparison [Engine/DataFeeds/UniverseSelection.cs:195-198]().

When `Universe.Unchanged` is returned, the `UniverseSelection` class:
- Skips the symbol-by-symbol comparison.
- Still checks for pending removals via `PendingRemovalsManager.CheckPendingRemovals()` [Engine/DataFeeds/UniverseSelection.cs:189-192]().
- Returns `SecurityChanges.None` if no removals occurred.

### Fine Fundamental Data Integration

For fundamental universes such as `QC500UniverseSelectionModel` [Algorithm.Framework/Selection/QC500UniverseSelectionModel.cs:29](), selection occurs in two distinct stages:
1. **Coarse Selection (`SelectCoarse`)**: Filters `CoarseFundamental` data based on dollar volume, price, and volume [Algorithm.Framework/Selection/QC500UniverseSelectionModel.cs:61-94]().
2. **Fine Selection (`SelectFine`)**: Applies detailed filters on `FineFundamental` data (country, exchange, IPO date, market cap, sector groupings) [Algorithm.Framework/Selection/QC500UniverseSelectionModel.cs:103-149]().

Properties like `FineFundamental` expose deep financial statement metrics, asset classifications, and valuation ratios [Common/Data/Fundamental/Generated/FineFundamental.cs:26-83](), `OperationRatios` [Common/Data/Fundamental/Generated/OperationRatios.cs:29-137](), and `ValuationRatios` [Common/Data/Fundamental/Generated/ValuationRatios.cs:29-150]().

Sources:
- [Engine/DataFeeds/UniverseSelection.cs:189-198]()
- [Algorithm.Framework/Selection/QC500UniverseSelectionModel.cs:29-165]()
- [Common/Data/Fundamental/Generated/FineFundamental.cs:26-111]()

## Pending Additions and Removals

The `UniverseSelection` class uses time-based tracking for additions and removals to ensure securities are added/removed at the correct frontier time.

### Pending Security Additions

The `_pendingSecurityAdditions` dictionary [Engine/DataFeeds/UniverseSelection.cs:38]() tracks securities awaiting addition. Securities are added to the algorithm when the frontier advances past their addition time [Engine/DataFeeds/UniverseSelection.cs:222-230](). This ensures temporal consistency: securities are added at the time they were selected, not when the subscription is created.

### Pending Removals Manager

The `PendingRemovalsManager` [Engine/DataFeeds/UniverseSelection.cs:39]() enforces:

1. **Minimum Time in Universe**: Securities cannot be removed before `UniverseSettings.MinimumTimeInUniverse` has elapsed.
2. **Open Positions**: Securities with open positions are not removed.
3. **Open Orders**: Securities with open orders are not removed.
4. **Multi-Universe Membership**: Securities in multiple universes are not fully removed.

Sources:
- [Engine/DataFeeds/UniverseSelection.cs:38-39]()
- [Engine/DataFeeds/UniverseSelection.cs:216-230]()

## Currency Conversion Data Feeds

The `EnsureCurrencyDataFeeds()` method [Engine/DataFeeds/UniverseSelection.cs:320-445]() ensures that the necessary currency conversion data feeds exist for all securities in the universe.

### Currency Conversion Workflow

```mermaid
flowchart TD
    US["UniverseSelection"] --> Check{"For each<br/>new security"}
    Check --> QuoteCurrency["Get security.QuoteCurrency"]
    QuoteCurrency --> NeedConversion{"QuoteCurrency !=<br/>AccountCurrency?"}
    
    NeedConversion -->|Yes| CheckExists{"Conversion feed<br/>exists?"}
    NeedConversion -->|No| NextSec["Next security"]
    
    CheckExists -->|No| CreateConfig["CurrencySubscriptionDataConfigManager.<br/>GetCurrencyDataConfig"]
    CheckExists -->|Yes| NextSec
    
    CreateConfig --> CreateSec["Create currency<br/>conversion Security"]
    CreateSec --> AddInternal["InternalSubscriptionManager.<br/>AddSubscription"]
    AddInternal --> DataMgr["DataManager.<br/>AddSubscription"]
    DataMgr --> NextSec
```

These internal subscriptions are automatically created and removed as needed to support cross-currency trading [Engine/DataFeeds/UniverseSelection.cs:85-92]().

Sources:
- [Engine/DataFeeds/UniverseSelection.cs:320-445]()
- [Engine/DataFeeds/UniverseSelection.cs:85-92]()

## Option and Future Chain Universes

Derivative universes (`OptionChainUniverse` and `FuturesChainUniverse`) dynamically generate contracts based on underlying security prices and expiration/strike filters.

- **Option Chain Universes**: Filter option contracts using `OptionFilterUniverse` rules (expiration range, strike price range, moneyness, etc.) [Tests/Engine/DataFeeds/UniverseSelectionTests.cs:41-73]().
- **Future Chain Universes**: Dynamically subscribe to future contract expirations matching specified filter criteria.

Sources:
- [Tests/Engine/DataFeeds/UniverseSelectionTests.cs:41-143]()

---

# Page: Market Hours and Symbol Properties

# Market Hours and Symbol Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/Collective2PortfolioSignalExportDemonstrationAlgorithm.cs](Algorithm.CSharp/Collective2PortfolioSignalExportDemonstrationAlgorithm.cs)
- [Algorithm.CSharp/Collective2SignalExportDemonstrationAlgorithm.cs](Algorithm.CSharp/Collective2SignalExportDemonstrationAlgorithm.cs)
- [Algorithm.CSharp/CustomDataUsingMapFileRegressionAlgorithm.cs](Algorithm.CSharp/CustomDataUsingMapFileRegressionAlgorithm.cs)
- [Algorithm.CSharp/HistoryWithSymbolChangesRegressionAlgorithm.cs](Algorithm.CSharp/HistoryWithSymbolChangesRegressionAlgorithm.cs)
- [Algorithm.CSharp/NumeraiSignalExportDemonstrationAlgorithm.cs](Algorithm.CSharp/NumeraiSignalExportDemonstrationAlgorithm.cs)
- [Algorithm.CSharp/OptionsExpiredContractRegression.cs](Algorithm.CSharp/OptionsExpiredContractRegression.cs)
- [Algorithm.Python/Collective2PortfolioSignalExportDemonstrationAlgorithm.py](Algorithm.Python/Collective2PortfolioSignalExportDemonstrationAlgorithm.py)
- [Algorithm.Python/Collective2SignalExportDemonstrationAlgorithm.py](Algorithm.Python/Collective2SignalExportDemonstrationAlgorithm.py)
- [Algorithm.Python/CrunchDAOSignalExportDemonstrationAlgorithm.py](Algorithm.Python/CrunchDAOSignalExportDemonstrationAlgorithm.py)
- [Algorithm.Python/CustomDataUsingMapFileRegressionAlgorithm.py](Algorithm.Python/CustomDataUsingMapFileRegressionAlgorithm.py)
- [Algorithm.Python/NumeraiSignalExportDemonstrationAlgorithm.py](Algorithm.Python/NumeraiSignalExportDemonstrationAlgorithm.py)
- [Common/Algorithm/Framework/Portfolio/SignalExports/Collective2SignalExport.cs](Common/Algorithm/Framework/Portfolio/SignalExports/Collective2SignalExport.cs)
- [Common/Algorithm/Framework/Portfolio/SignalExports/CrunchDAOSignalExport.cs](Common/Algorithm/Framework/Portfolio/SignalExports/CrunchDAOSignalExport.cs)
- [Common/Algorithm/Framework/Portfolio/SignalExports/NumeraiSignalExport.cs](Common/Algorithm/Framework/Portfolio/SignalExports/NumeraiSignalExport.cs)
- [Common/Data/IDataAggregator.cs](Common/Data/IDataAggregator.cs)
- [Common/Market.cs](Common/Market.cs)
- [Common/Orders/Fees/InteractiveBrokersFeeModel.cs](Common/Orders/Fees/InteractiveBrokersFeeModel.cs)
- [Common/Securities/Future/Futures.cs](Common/Securities/Future/Futures.cs)
- [Common/Securities/Future/FuturesExpiryFunctions.cs](Common/Securities/Future/FuturesExpiryFunctions.cs)
- [Common/Securities/Future/FuturesExpiryUtilityFunctions.cs](Common/Securities/Future/FuturesExpiryUtilityFunctions.cs)
- [Common/Securities/Future/FuturesListings.cs](Common/Securities/Future/FuturesListings.cs)
- [Common/Securities/FutureOption/FuturesOptionsExpiryFunctions.cs](Common/Securities/FutureOption/FuturesOptionsExpiryFunctions.cs)
- [Common/Securities/FutureOption/FuturesOptionsSymbolMappings.cs](Common/Securities/FutureOption/FuturesOptionsSymbolMappings.cs)
- [Common/Securities/FutureOption/FuturesOptionsUnderlyingMapper.cs](Common/Securities/FutureOption/FuturesOptionsUnderlyingMapper.cs)
- [Common/Securities/LocalMarketHours.cs](Common/Securities/LocalMarketHours.cs)
- [Common/Securities/MarketHoursDatabase.cs](Common/Securities/MarketHoursDatabase.cs)
- [Common/Securities/MarketHoursSegment.cs](Common/Securities/MarketHoursSegment.cs)
- [Common/Securities/MarketHoursState.cs](Common/Securities/MarketHoursState.cs)
- [Common/Securities/SecurityDatabaseKey.cs](Common/Securities/SecurityDatabaseKey.cs)
- [Common/Securities/SecurityExchangeHours.cs](Common/Securities/SecurityExchangeHours.cs)
- [Common/Securities/SymbolProperties.cs](Common/Securities/SymbolProperties.cs)
- [Common/Securities/SymbolPropertiesDatabase.cs](Common/Securities/SymbolPropertiesDatabase.cs)
- [Common/SecurityIdentifier.cs](Common/SecurityIdentifier.cs)
- [Common/Symbol.cs](Common/Symbol.cs)
- [Common/SymbolRepresentation.cs](Common/SymbolRepresentation.cs)
- [Common/Util/MarketHoursDatabaseJsonConverter.cs](Common/Util/MarketHoursDatabaseJsonConverter.cs)
- [Data/market-hours/market-hours-database.json](Data/market-hours/market-hours-database.json)
- [Data/symbol-properties/symbol-properties-database.csv](Data/symbol-properties/symbol-properties-database.csv)
- [Engine/DataFeeds/Enumerators/AuxiliaryDataEnumerator.cs](Engine/DataFeeds/Enumerators/AuxiliaryDataEnumerator.cs)
- [Engine/DataFeeds/Enumerators/DelistingEventProvider.cs](Engine/DataFeeds/Enumerators/DelistingEventProvider.cs)
- [Engine/DataFeeds/Enumerators/DividendEventProvider.cs](Engine/DataFeeds/Enumerators/DividendEventProvider.cs)
- [Engine/DataFeeds/Enumerators/Factories/CorporateEventEnumeratorFactory.cs](Engine/DataFeeds/Enumerators/Factories/CorporateEventEnumeratorFactory.cs)
- [Engine/DataFeeds/Enumerators/Factories/SubscriptionDataReaderSubscriptionEnumeratorFactory.cs](Engine/DataFeeds/Enumerators/Factories/SubscriptionDataReaderSubscriptionEnumeratorFactory.cs)
- [Engine/DataFeeds/Enumerators/ITradableDateEventProvider.cs](Engine/DataFeeds/Enumerators/ITradableDateEventProvider.cs)
- [Engine/DataFeeds/Enumerators/MappingEventProvider.cs](Engine/DataFeeds/Enumerators/MappingEventProvider.cs)
- [Engine/DataFeeds/Enumerators/SplitEventProvider.cs](Engine/DataFeeds/Enumerators/SplitEventProvider.cs)
- [Tests/Algorithm/Framework/Portfolio/SignalExportTargetTests.cs](Tests/Algorithm/Framework/Portfolio/SignalExportTargetTests.cs)
- [Tests/Common/Orders/Fees/InteractiveBrokersFeeModelTests.cs](Tests/Common/Orders/Fees/InteractiveBrokersFeeModelTests.cs)
- [Tests/Common/Securities/Cryptos/CryptoTests.cs](Tests/Common/Securities/Cryptos/CryptoTests.cs)
- [Tests/Common/Securities/FutureOption/FuturesOptionsExpiryFunctionsTests.cs](Tests/Common/Securities/FutureOption/FuturesOptionsExpiryFunctionsTests.cs)
- [Tests/Common/Securities/FutureOption/FuturesOptionsUnderlyingMapperTests.cs](Tests/Common/Securities/FutureOption/FuturesOptionsUnderlyingMapperTests.cs)
- [Tests/Common/Securities/Futures/FuturesExpiryFunctionsTests.cs](Tests/Common/Securities/Futures/FuturesExpiryFunctionsTests.cs)
- [Tests/Common/Securities/Futures/FuturesExpiryUtilityFunctionsTests.cs](Tests/Common/Securities/Futures/FuturesExpiryUtilityFunctionsTests.cs)
- [Tests/Common/Securities/LocalMarketHoursTests.cs](Tests/Common/Securities/LocalMarketHoursTests.cs)
- [Tests/Common/Securities/MarketHoursDatabaseTests.cs](Tests/Common/Securities/MarketHoursDatabaseTests.cs)
- [Tests/Common/Securities/SecurityDatabaseKeyTests.cs](Tests/Common/Securities/SecurityDatabaseKeyTests.cs)
- [Tests/Common/Securities/SecurityExchangeHoursTests.cs](Tests/Common/Securities/SecurityExchangeHoursTests.cs)
- [Tests/Common/Securities/SecurityIdentifierTests.cs](Tests/Common/Securities/SecurityIdentifierTests.cs)
- [Tests/Common/Securities/SymbolPropertiesDatabaseTests.cs](Tests/Common/Securities/SymbolPropertiesDatabaseTests.cs)
- [Tests/Common/SymbolRepresentationTests.cs](Tests/Common/SymbolRepresentationTests.cs)
- [Tests/Common/SymbolTests.cs](Tests/Common/SymbolTests.cs)
- [Tests/Common/Util/MarketHoursDatabaseJsonConverterTests.cs](Tests/Common/Util/MarketHoursDatabaseJsonConverterTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/AuxiliaryDataEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/AuxiliaryDataEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/DelistingEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/DelistingEnumeratorTests.cs)
- [Tests/Indicators/DelayTests.cs](Tests/Indicators/DelayTests.cs)
- [Tests/TestData/FuturesExpiryFunctionsTestData.xml](Tests/TestData/FuturesExpiryFunctionsTestData.xml)
- [Tests/TestData/SampleMarketHoursDatabase.json](Tests/TestData/SampleMarketHoursDatabase.json)
- [ToolBox/AlgoSeekFuturesConverter/AlgoSeek.US.Futures.PriceMultipliers.1.1.csv](ToolBox/AlgoSeekFuturesConverter/AlgoSeek.US.Futures.PriceMultipliers.1.1.csv)

</details>



## Purpose and Scope

This document describes the systems in LEAN that define and manage **market hours** and **symbol properties** for all supported security types and markets. It covers:

- The Market Hours Database: how trading sessions, holidays, and special market events are defined and accessed via `MarketHoursDatabase` and `SecurityExchangeHours`.
- The Symbol Properties Database: how instrument-level properties (contract size, quote currency, tick size, and lot size) are defined in `symbol-properties-database.csv`.
- Futures expiry functions: how expiry dates for futures contracts are calculated using `FuturesExpiryFunctions`.
- Security identifiers and symbols: how `SecurityIdentifier` and `Symbol` encode immutable metadata across the engine.

These systems ensure that LEAN algorithms respect exchange schedules and use correct contract specifications for portfolio calculations and order validation.

---

## Overview: Where Market Hours and Symbol Properties Fit

The Market Hours and Symbol Properties systems provide the metadata required by the `Security` class to function correctly. This metadata informs the data feed on when to emit data, the brokerage model on when orders are allowed, and the portfolio manager on how to value holdings.

### Diagram: System Context for Market Hours and Symbol Properties

```mermaid
flowchart TB
    subgraph "DataFiles"
        MHDB_JSON["market-hours-database.json"]
        SPDB_CSV["symbol-properties-database.csv"]
    end
    
    subgraph "DatabaseClasses"
        MHDB["MarketHoursDatabase"]
        SPDB["SymbolPropertiesDatabase"]
        FuturesExpiry["FuturesExpiryFunctions"]
    end
    
    subgraph "CoreEntities"
        SubscriptionDataReader["SubscriptionDataReader"]
        Security["Security"]
        FeeModel["InteractiveBrokersFeeModel"]
        SymbolProperties["SymbolProperties"]
        ExchangeHours["SecurityExchangeHours"]
    end

    MHDB_JSON -- "parsed by" --> MHDB
    SPDB_CSV -- "parsed by" --> SPDB
    
    MHDB -- "GetEntry()" --> SubscriptionDataReader
    MHDB -- "GetExchangeHours()" --> ExchangeHours
    ExchangeHours -- "assigned to" --> Security
    
    SPDB -- "GetSymbolProperties()" --> SymbolProperties
    SymbolProperties -- "assigned to" --> Security
    SymbolProperties -- "queried by" --> FeeModel
    
    FuturesExpiry -- "FuturesExpiryFunction()" --> Security
```
Sources:  
- [Common/Securities/MarketHoursDatabase.cs:34-43]()
- [Common/Securities/SymbolPropertiesDatabase.cs:27-30]()
- [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:116-136]()
- [Common/Securities/Future/FuturesExpiryFunctions.cs:30-40]()

---

## Market Hours Database

The **Market Hours Database** defines the trading sessions, holidays, early closes, and late opens for each supported market and security type.

### Structure

- **File:** `Data/market-hours/market-hours-database.json` [Data/market-hours/market-hours-database.json:1-310]()
- **Entry Key Pattern:** `"<SecurityType>-<market>-[<symbol>]"` where `[*]` is wildcard [Common/Securities/MarketHoursDatabase.cs:150-156]()
- **Fields:**
  - `dataTimeZone`: Time zone for data timestamps [Data/market-hours/market-hours-database.json:4-4]()
  - `exchangeTimeZone`: Time zone for the exchange [Data/market-hours/market-hours-database.json:5-5]()
  - `sunday` ... `saturday`: Arrays of trading session objects [Data/market-hours/market-hours-database.json:6-92]()
  - `holidays`: List of holiday dates [Data/market-hours/market-hours-database.json:93-123]()

#### Trading Session Object Structure

Each day can have multiple segments defined by `MarketHoursSegment`:
- `start`: Start time (e.g., "09:30:00") [Data/market-hours/market-hours-database.json:14-14]()
- `end`: End time (e.g., "16:00:00") [Data/market-hours/market-hours-database.json:15-15]()
- `state`: Session type - `market`, `premarket`, or `postmarket` [Data/market-hours/market-hours-database.json:16-16]()

### Access in Code

The database is loaded via `MarketHoursDatabase.FromDataFolder()` [Common/Securities/MarketHoursDatabase.cs:118-133](). It returns `SecurityExchangeHours` objects which encapsulate the logic for checking if the market is open at a specific time.

#### Key Code Entities

- `MarketHoursDatabase`: Singleton-like access to the JSON data [Common/Securities/MarketHoursDatabase.cs:34-34]().
- `SecurityExchangeHours`: Represents the full schedule for a security [Common/Securities/SecurityExchangeHours.cs:33-33]().
- `LocalMarketHours`: Represents the hours for a single day of the week [Common/Securities/SecurityExchangeHours.cs:43-50]().
- `MarketHoursState`: Enum for `Market`, `PreMarket`, and `PostMarket` [Data/market-hours/market-hours-database.json:11-21]().

#### Usage Example

```csharp
var database = MarketHoursDatabase.FromDataFolder();
// Get exchange hours for US Equities
var exchangeHours = database.GetExchangeHours(Market.USA, null, SecurityType.Equity);
// Check if market is open at a specific UTC time
bool isOpen = exchangeHours.IsOpen(utcDateTime, extendedMarketHours: false);
```
Sources:
- [Common/Securities/MarketHoursDatabase.cs:83-98]()
- [Common/Securities/SecurityExchangeHours.cs:139-160]()

---

## Symbol Properties Database

The **Symbol Properties Database** defines static properties such as contract size, quote currency, and tick size.

### Structure

- **File:** `Data/symbol-properties/symbol-properties-database.csv` [Data/symbol-properties/symbol-properties-database.csv:1-1]()
- **Columns:** `market`, `symbol`, `type`, `description`, `quote_currency`, `contract_multiplier`, `minimum_price_variation`, `lot_size`, `market_ticker`, `minimum_order_size`, `price_magnifier`, `strike_multiplier`. [Data/symbol-properties/symbol-properties-database.csv:1-1]()

#### Wildcards and Defaults
Entries like `interactivebrokers,[*],cfd,,USD,1,0.01,1` [Data/symbol-properties/symbol-properties-database.csv:93-93]() provide default properties for all symbols of a specific type in a market.

### Access in Code

The `SymbolPropertiesDatabase` class loads the CSV and provides O(1) lookups via `SecurityDatabaseKey` [Common/Securities/SymbolPropertiesDatabase.cs:27-59]().

#### Key Code Entities

- `SymbolPropertiesDatabase`: Manager for symbol properties [Common/Securities/SymbolPropertiesDatabase.cs:27-27]().
- `SymbolProperties`: Data class holding the properties [Common/Securities/SymbolProperties.cs:1-1]().
- `SecurityDatabaseKey`: Key structure using Market, Symbol, and SecurityType [Common/Securities/SymbolPropertiesDatabase.cs:49-49]().

#### Usage Example

```csharp
var spdb = SymbolPropertiesDatabase.FromDataFolder();
var props = spdb.GetSymbolProperties(Market.USA, symbol, SecurityType.Equity, "USD");
decimal tickSize = props.MinimumPriceVariation;
```
Sources:
- [Common/Securities/SymbolPropertiesDatabase.cs:91-121]()
- [Data/symbol-properties/symbol-properties-database.csv:7-15]()

---

## Symbol and Security Identifier Architecture

LEAN separates the human-readable ticker value from the immutable backend definition via `Symbol` and `SecurityIdentifier`.

### Symbol and SecurityIdentifier Interaction

```mermaid
classDiagram
    class Symbol {
        +SecurityIdentifier ID
        +string Value
        +Symbol Canonical
        +bool HasUnderlying
        +Create(string ticker, SecurityType securityType, string market) Symbol
    }
    
    class SecurityIdentifier {
        +string Symbol
        +SecurityType SecurityType
        +string Market
        +DateTime Date
        +decimal StrikePrice
        +OptionRight OptionRight
        +OptionStyle OptionStyle
        +SecurityIdentifier Underlying
        +GenerateEquity(string ticker, string market) SecurityIdentifier
        +GenerateFuture(DateTime date, string ticker, string market) SecurityIdentifier
    }

    Symbol --> SecurityIdentifier : "contains ID"
    SecurityIdentifier --> SecurityIdentifier : "_underlying (for derivatives)"
```
Sources:
- [Common/Symbol.cs:26-35]()
- [Common/SecurityIdentifier.cs:31-42]()

---

## Futures Expiry Functions

Futures contracts require complex logic to determine the exact expiry date, often involving business days and holidays.

### Logic Implementation

Expiry logic is centralized in `FuturesExpiryFunctions.cs` [Common/Securities/Future/FuturesExpiryFunctions.cs:25-25](). It uses a dictionary of functions to calculate the `DateTime` of expiry given a contract month and year.

#### Common Patterns
- **Nth Last Business Day:** Used by Gold (GC) and Silver (SI) [Common/Securities/Future/FuturesExpiryFunctions.cs:51-71]().
- **Third Friday:** Used by many index futures like ES [Common/Securities/Future/FuturesExpiryFunctions.cs:1-100]().
- **Holiday Handling:** Functions query `MarketHoursDatabase` to retrieve the correct holiday list for the specific exchange [Common/Securities/Future/FuturesExpiryFunctions.cs:57-58]().

### Diagram: Futures Expiry Function Resolution

```mermaid
flowchart LR
    Symbol["Symbol (Future)"]
    FEF["FuturesExpiryFunctions"]
    FEDict["FuturesExpiryDictionary"]
    Utility["FuturesExpiryUtilityFunctions"]
    MHDB["MarketHoursDatabase"]
    
    Symbol -- "passed to" --> FEF
    FEF -- "looks up in" --> FEDict
    FEDict -- "returns" --> ExpiryFunc["Func<DateTime, DateTime>"]
    ExpiryFunc -- "calls" --> Utility
    Utility -- "gets holidays from" --> MHDB
    ExpiryFunc -- "returns" --> ExpiryDate["Expiry DateTime"]
```
Sources:
- [Common/Securities/Future/FuturesExpiryFunctions.cs:30-40]()
- [Common/Securities/Future/FuturesExpiryFunctions.cs:47-60]()
- [Tests/Common/Securities/Futures/FuturesExpiryFunctionsTests.cs:86-95]()

---

## Market and Index Helpers

LEAN provides helper classes to map tickers to their respective exchanges and markets, particularly for Indices.

- **Market Class:** Contains static string constants for all supported markets (e.g., `Market.USA`, `Market.CME`, `Market.EUREX`) [Common/Securities/Future/FuturesExpiryFunctions.cs:51-55]().

Sources:
- [Common/Market.cs:25-76]()

---

## Summary of Key Functions

| Class | Method | Description |
|-------|--------|-------------|
| `MarketHoursDatabase` | `GetExchangeHours` | Retrieves the `SecurityExchangeHours` for a security. |
| `SymbolPropertiesDatabase` | `GetSymbolProperties` | Retrieves the `SymbolProperties` (multiplier, tick size, etc). |
| `SecurityExchangeHours` | `IsOpen` | Checks if the exchange is open at a given time. |
| `FuturesExpiryFunctions` | `FuturesExpiryFunction` | Returns the function to calculate expiry for a specific future. |
| `Symbol` | `Create` | Factory method to construct standard symbols across asset classes. |

Sources:
- [Common/Securities/MarketHoursDatabase.cs:95-98]()
- [Common/Securities/SymbolPropertiesDatabase.cs:91-121]()
- [Common/Securities/Future/FuturesExpiryFunctions.cs:30-40]()
- [Common/Symbol.cs:64-123]()

---

# Page: Subscription Management

# Subscription Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/BaseFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/BaseFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/EmaCrossAlphaModelFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/EmaCrossAlphaModelFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/HistoricalReturnsAlphaModelFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/HistoricalReturnsAlphaModelFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/MacdAlphaModelFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/MacdAlphaModelFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/OnWarmupFinishedScheduledUniverseRegressionAlgorithm.cs](Algorithm.CSharp/OnWarmupFinishedScheduledUniverseRegressionAlgorithm.cs)
- [Algorithm.CSharp/PeriodConsolidatorRegressionAlgorithm.cs](Algorithm.CSharp/PeriodConsolidatorRegressionAlgorithm.cs)
- [Algorithm.CSharp/RsiAlphaModelFrameworkRegressionAlgorithm.cs](Algorithm.CSharp/RsiAlphaModelFrameworkRegressionAlgorithm.cs)
- [Algorithm.CSharp/ScheduledUniverseRegressionAlgorithm.cs](Algorithm.CSharp/ScheduledUniverseRegressionAlgorithm.cs)
- [Algorithm.CSharp/StrictEndTimeLowerResolutionFillForwardRegressionAlgorithm.cs](Algorithm.CSharp/StrictEndTimeLowerResolutionFillForwardRegressionAlgorithm.cs)
- [Algorithm.CSharp/StrictEndTimeLowerResolutionFillForwardWithExtendedMarketHoursRegressionAlgorithm.cs](Algorithm.CSharp/StrictEndTimeLowerResolutionFillForwardWithExtendedMarketHoursRegressionAlgorithm.cs)
- [Algorithm.CSharp/TimeRulesDefaultTimeZoneRegressionAlgorithm.cs](Algorithm.CSharp/TimeRulesDefaultTimeZoneRegressionAlgorithm.cs)
- [Algorithm.CSharp/TrainingExampleAlgorithm.cs](Algorithm.CSharp/TrainingExampleAlgorithm.cs)
- [Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs](Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs)
- [Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs](Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs)
- [Algorithm.Framework/Alphas/HistoricalReturnsAlphaModel.cs](Algorithm.Framework/Alphas/HistoricalReturnsAlphaModel.cs)
- [Algorithm.Python/HistoricalReturnsAlphaModelFrameworkRegressionAlgorithm.py](Algorithm.Python/HistoricalReturnsAlphaModelFrameworkRegressionAlgorithm.py)
- [Brokerages/Backtesting/BacktestingBrokerageFactory.cs](Brokerages/Backtesting/BacktestingBrokerageFactory.cs)
- [Brokerages/BrokerageFactory.cs](Brokerages/BrokerageFactory.cs)
- [Brokerages/Paper/PaperBrokerage.cs](Brokerages/Paper/PaperBrokerage.cs)
- [Brokerages/Paper/PaperBrokerageFactory.cs](Brokerages/Paper/PaperBrokerageFactory.cs)
- [Common/Currencies.cs](Common/Currencies.cs)
- [Common/Data/Consolidators/BaseDataConsolidator.cs](Common/Data/Consolidators/BaseDataConsolidator.cs)
- [Common/Data/Consolidators/DynamicDataConsolidator.cs](Common/Data/Consolidators/DynamicDataConsolidator.cs)
- [Common/Data/Consolidators/OpenInterestConsolidator.cs](Common/Data/Consolidators/OpenInterestConsolidator.cs)
- [Common/Data/Consolidators/PeriodCountConsolidatorBase.cs](Common/Data/Consolidators/PeriodCountConsolidatorBase.cs)
- [Common/Data/Consolidators/QuoteBarConsolidator.cs](Common/Data/Consolidators/QuoteBarConsolidator.cs)
- [Common/Data/Consolidators/TickConsolidator.cs](Common/Data/Consolidators/TickConsolidator.cs)
- [Common/Data/Consolidators/TickQuoteBarConsolidator.cs](Common/Data/Consolidators/TickQuoteBarConsolidator.cs)
- [Common/Data/Consolidators/TradeBarConsolidator.cs](Common/Data/Consolidators/TradeBarConsolidator.cs)
- [Common/Data/Consolidators/TradeBarConsolidatorBase.cs](Common/Data/Consolidators/TradeBarConsolidatorBase.cs)
- [Common/Data/SubscriptionDataConfig.cs](Common/Data/SubscriptionDataConfig.cs)
- [Common/Data/SubscriptionManager.cs](Common/Data/SubscriptionManager.cs)
- [Common/Data/UniverseSelection/ScheduledUniverse.cs](Common/Data/UniverseSelection/ScheduledUniverse.cs)
- [Common/Interfaces/IAlgorithmSubscriptionManager.cs](Common/Interfaces/IAlgorithmSubscriptionManager.cs)
- [Common/Interfaces/IBrokerageFactory.cs](Common/Interfaces/IBrokerageFactory.cs)
- [Common/Securities/Cash.cs](Common/Securities/Cash.cs)
- [Common/Securities/CashBook.cs](Common/Securities/CashBook.cs)
- [Common/Securities/SecurityManager.cs](Common/Securities/SecurityManager.cs)
- [Common/Securities/SecurityPortfolioManager.cs](Common/Securities/SecurityPortfolioManager.cs)
- [Data/equity/usa/second/aig/20131004_trade.zip](Data/equity/usa/second/aig/20131004_trade.zip)
- [Engine/DataFeeds/DataFeedPacket.cs](Engine/DataFeeds/DataFeedPacket.cs)
- [Engine/DataFeeds/DataManager.cs](Engine/DataFeeds/DataManager.cs)
- [Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs](Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs)
- [Engine/DataFeeds/Enumerators/LiveFillForwardEnumerator.cs](Engine/DataFeeds/Enumerators/LiveFillForwardEnumerator.cs)
- [Engine/DataFeeds/InternalSubscriptionManager.cs](Engine/DataFeeds/InternalSubscriptionManager.cs)
- [Engine/DataFeeds/LiveSynchronizer.cs](Engine/DataFeeds/LiveSynchronizer.cs)
- [Engine/DataFeeds/SubscriptionSynchronizer.cs](Engine/DataFeeds/SubscriptionSynchronizer.cs)
- [Engine/DataFeeds/Synchronizer.cs](Engine/DataFeeds/Synchronizer.cs)
- [Engine/TransactionHandlers/BacktestingTransactionHandler.cs](Engine/TransactionHandlers/BacktestingTransactionHandler.cs)
- [Engine/TransactionHandlers/ITransactionHandler.cs](Engine/TransactionHandlers/ITransactionHandler.cs)
- [QuantConnect.Lean.sln.DotSettings](QuantConnect.Lean.sln.DotSettings)
- [Tests/Algorithm/AlgorithmRegisterIndicatorTests.cs](Tests/Algorithm/AlgorithmRegisterIndicatorTests.cs)
- [Tests/Brokerages/Paper/PaperBrokerageTests.cs](Tests/Brokerages/Paper/PaperBrokerageTests.cs)
- [Tests/Common/CurrenciesTests.cs](Tests/Common/CurrenciesTests.cs)
- [Tests/Common/Data/BaseDataConsolidatorTests.cs](Tests/Common/Data/BaseDataConsolidatorTests.cs)
- [Tests/Common/Data/DynamicDataConsolidatorTests.cs](Tests/Common/Data/DynamicDataConsolidatorTests.cs)
- [Tests/Common/Data/PeriodCountConsolidatorTests.cs](Tests/Common/Data/PeriodCountConsolidatorTests.cs)
- [Tests/Common/Data/QuoteBarConsolidatorTests.cs](Tests/Common/Data/QuoteBarConsolidatorTests.cs)
- [Tests/Common/Data/SubscriptionManagerTests.cs](Tests/Common/Data/SubscriptionManagerTests.cs)
- [Tests/Common/Data/TickConsolidatorTests.cs](Tests/Common/Data/TickConsolidatorTests.cs)
- [Tests/Common/Data/TickQuoteBarConsolidatorTests.cs](Tests/Common/Data/TickQuoteBarConsolidatorTests.cs)
- [Tests/Common/Data/TradeBarConsolidatorTests.cs](Tests/Common/Data/TradeBarConsolidatorTests.cs)
- [Tests/Common/Data/UniverseSelection/ScheduledUniverseTests.cs](Tests/Common/Data/UniverseSelection/ScheduledUniverseTests.cs)
- [Tests/Common/Securities/CashBookTests.cs](Tests/Common/Securities/CashBookTests.cs)
- [Tests/Common/Securities/CashTests.cs](Tests/Common/Securities/CashTests.cs)
- [Tests/Common/Securities/SecurityManagerTests.cs](Tests/Common/Securities/SecurityManagerTests.cs)
- [Tests/Common/Securities/SecurityPortfolioManagerTests.cs](Tests/Common/Securities/SecurityPortfolioManagerTests.cs)
- [Tests/Engine/DataFeeds/CustomLiveDataFeedTests.cs](Tests/Engine/DataFeeds/CustomLiveDataFeedTests.cs)
- [Tests/Engine/DataFeeds/DataManagerStub.cs](Tests/Engine/DataFeeds/DataManagerStub.cs)
- [Tests/Engine/DataFeeds/Enumerators/FillForwardEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/FillForwardEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/LiveFillForwardEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/LiveFillForwardEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/FileSystemDataFeedTests.cs](Tests/Engine/DataFeeds/FileSystemDataFeedTests.cs)
- [Tests/Engine/DataFeeds/InternalSubscriptionManagerTests.cs](Tests/Engine/DataFeeds/InternalSubscriptionManagerTests.cs)
- [Tests/Engine/DataFeeds/LiveCoarseUniverseTests.cs](Tests/Engine/DataFeeds/LiveCoarseUniverseTests.cs)
- [Tests/Engine/DataFeeds/SubscriptionSynchronizerTests.cs](Tests/Engine/DataFeeds/SubscriptionSynchronizerTests.cs)
- [Tests/TestData/FillForwardBars.zip](Tests/TestData/FillForwardBars.zip)
- [Tests/TestData/FillForwardStrictEndTimeHourRegressionAlgorithm.zip](Tests/TestData/FillForwardStrictEndTimeHourRegressionAlgorithm.zip)
- [Tests/TestData/FillForwardStrictEndTimeMinuteRegressionAlgorithm.zip](Tests/TestData/FillForwardStrictEndTimeMinuteRegressionAlgorithm.zip)
- [ToolBox/TickAggregator.cs](ToolBox/TickAggregator.cs)

</details>



Subscription management in LEAN coordinates data requests, reads data streams from historical sources or live queues, and synchronizes multi-asset subscriptions into chronological `Slice` and `TimeSlice` objects. This subsystem handles fill-forward logic, corporate action scaling, symbol mapping, consolidators, internal feeds (such as currency conversions), and the transition from historical warmup to live execution.

## SubscriptionSynchronizer and TimeSlice Creation

The `SubscriptionSynchronizer` (`[Engine/DataFeeds/SubscriptionSynchronizer.cs:30]()`) is the central component responsible for pulling data from active subscriptions and aligning them into discrete time slices. It monitors a collection of `Subscription` instances, invokes their underlying enumerators up to the current frontier UTC time, and constructs a `TimeSlice` via `TimeSliceFactory`.

### Diagram: Subscription Synchronization Flow

```mermaid
graph TD
    SubscriptionSynchronizer["SubscriptionSynchronizer"] -->|Calls| Subscription["Subscription"]
    Subscription -->|Enumerates| IEnumerator["IEnumerator<BaseData>"]
    SubscriptionSynchronizer -->|Produces| TimeSlice["TimeSlice"]
    TimeSlice -->|Contains| Slice["Slice"]
    SubscriptionSynchronizer -->|Notifies| UniverseSelection["UniverseSelection"]
```
**Sources:**
[Engine/DataFeeds/SubscriptionSynchronizer.cs:30-100]()

## SubscriptionDataReader and Data Configuration

Data subscription parameters are defined by `SubscriptionDataConfig` (`[Common/Data/SubscriptionDataConfig.cs:29]()`), which tracks properties such as `Symbol`, `Resolution`, `TickType`, `FillDataForward`, `ExtendedMarketHours`, `IsInternalFeed`, and `DataNormalizationMode`.

The `SubscriptionManager` (`[Common/Data/SubscriptionManager.cs:32]()`) provides an algorithm-facing API to add and manage these configurations. Beneath the abstraction, `SubscriptionDataReader` handles the low-level mechanics of fetching and parsing historical files (such as CSV/ZIP archives), applying map files for ticker renames, and loading factor files for splits and dividends.

### Diagram: Data Subscription Configuration and Flow

```mermaid
graph TD
    QCAlgorithm["QCAlgorithm"] -->|Calls| SubscriptionManager["SubscriptionManager"]
    SubscriptionManager -->|Creates| SubscriptionDataConfig["SubscriptionDataConfig"]
    SubscriptionDataConfig -->|Registered in| DataManager["DataManager"]
    DataManager -->|Instantiates| SubscriptionDataReader["SubscriptionDataReader"]
    SubscriptionDataReader -->|Yields| BaseData["BaseData"]
```
**Sources:**
[Common/Data/SubscriptionManager.cs:32-75](), [Common/Data/SubscriptionDataConfig.cs:29-80](), [Engine/DataFeeds/DataManager.cs:34-85]()

## The Enumerator Pipeline

Data flows through a pipeline of decorator enumerators that transform raw inputs into normalized, filtered, and synchronized streams.

| Enumerator | Responsibility |
| :--- | :--- |
| `SubscriptionDataReader` | Reads raw data records from disk or network streams. |
| `CorporateEventEnumerator` | Injects corporate actions (splits, dividends, delistings) into the data stream. |
| `FillForwardEnumerator` | Injects synthetic `BaseData` instances (`[Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs:36]`) when data gaps occur, based on `FillDataForward` settings. |
| `SubscriptionFilterEnumerator` | Filters data points against market hours, exchange calendars, and user-defined criteria. |

### Diagram: Data Transformation Pipeline

```mermaid
flowchart LR
    subgraph RawData["Raw Data Source"]
        Reader["SubscriptionDataReader"]
    end

    subgraph Pipeline["Transformation Layer"]
        Events["CorporateEventEnumerator"]
        FF["FillForwardEnumerator"]
        Filter["SubscriptionFilterEnumerator"]
    end

    subgraph Target["Consumer"]
        AlgorithmManager["AlgorithmManager"]
    end

    Reader --> Events
    Events --> FF
    FF --> Filter
    Filter --> AlgorithmManager
```
**Sources:**
[Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs:36-105]()

## Consolidators

Data consolidators (`IDataConsolidator`) transform data of one resolution or type into another (e.g., aggregating trade bars from trade bars, ticks into trade bars, or bars into custom time periods). Consolidators can be registered directly against a symbol or subscription via `SubscriptionManager` or algorithm helper methods. They operate inside the data feed pipeline or receive updates synchronously during `TimeSlice` dispatch, ensuring that indicators and algorithms receive consolidated bars at period boundaries.

**Sources:**
[Common/Data/SubscriptionManager.cs:32-75]()

## Warmup Handling and Internal Subscriptions

Warmup allows algorithms to process historical data before the official start date to seed technical indicators and models. The data feed handles warmup requests by setting a custom start time on subscription requests.

Furthermore, LEAN manages internal feeds (`isInternalFeed = true` in `SubscriptionDataConfig` `[Common/Data/SubscriptionDataConfig.cs:82]()`) which are hidden from the user's `OnData` method. These support core engine features:
- **Currency Conversion:** Automatically creating internal forex subscriptions (e.g., `USDJPY`) via `CashBook` (`[Common/Securities/CashBook.cs:117]`) and `Cash` (`[Common/Securities/Cash.cs:52]()`) to convert foreign asset values into the account currency.
- **Universe Selection:** Subscribing to coarse/fine fundamental data feeds.

### Diagram: Internal Currency Feed Setup

```mermaid
graph TD
    CashBook["CashBook"] -->|Invokes| EnsureCurrencyDataFeeds["Cash.EnsureCurrencyDataFeed"]
    EnsureCurrencyDataFeeds -->|Adds| SubscriptionManager["SubscriptionManager"]
    SubscriptionManager -->|Creates| Config["SubscriptionDataConfig (IsInternalFeed = true)"]
    Config -->|Subscribes via| DataManager["DataManager"]
```
**Sources:**
[Common/Securities/CashBook.cs:117-146](), [Common/Securities/Cash.cs:52-60](), [Common/Data/SubscriptionDataConfig.cs:82-83]()

## Summary of Key Classes

| Class | Role |
| :--- | :--- |
| `DataManager` | Orchestrates subscriptions across `IDataFeed` and `UniverseSelection` (`[Engine/DataFeeds/DataManager.cs:34]()`). |
| `SubscriptionManager` | Algorithm-facing manager for adding user subscriptions and setting up data configurations (`[Common/Data/SubscriptionManager.cs:32]()`). |
| `Subscription` | Encapsulates configuration and active enumeration state for a single data stream. |
| `SubscriptionDataReader` | Low-level parser for historical files and zip archives. |
| `SubscriptionSynchronizer` | Merges active subscription streams into ordered `TimeSlice` packets (`[Engine/DataFeeds/SubscriptionSynchronizer.cs:30]()`). |
| `FillForwardEnumerator` | Decorator enumerator providing gap-filling logic (`[Engine/DataFeeds/Enumerators/FillForwardEnumerator.cs:36]()`). |

**Sources:**
[Engine/DataFeeds/DataManager.cs:34-85](), [Common/Data/SubscriptionManager.cs:32-75](), [Engine/DataFeeds/SubscriptionSynchronizer.cs:30-100]()

---

# Page: Brokerage Integration

# Brokerage Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Brokerages/Brokerage.cs](Brokerages/Brokerage.cs)
- [Common/Brokerages/BloombergFixBrokerageModel.cs](Common/Brokerages/BloombergFixBrokerageModel.cs)
- [Common/Brokerages/BrokerageExtensions.cs](Common/Brokerages/BrokerageExtensions.cs)
- [Common/Brokerages/QuantBridgeBrokerageModel.cs](Common/Brokerages/QuantBridgeBrokerageModel.cs)
- [Common/Brokerages/TerminalLinkBrokerageModel.cs](Common/Brokerages/TerminalLinkBrokerageModel.cs)
- [Common/Interfaces/IBrokerage.cs](Common/Interfaces/IBrokerage.cs)
- [Common/Interfaces/IBrokerageCashSynchronizer.cs](Common/Interfaces/IBrokerageCashSynchronizer.cs)
- [Common/Orders/BloombergFixOrderProperties.cs](Common/Orders/BloombergFixOrderProperties.cs)
- [Common/Orders/FixOrderProperites.cs](Common/Orders/FixOrderProperites.cs)
- [Common/Orders/FixOrderProperties.cs](Common/Orders/FixOrderProperties.cs)
- [Common/Orders/QuantBridgeOrderProperties.cs](Common/Orders/QuantBridgeOrderProperties.cs)
- [Common/Orders/TerminalLinkOrderProperties.cs](Common/Orders/TerminalLinkOrderProperties.cs)
- [Common/Orders/TradingTechnologiesOrderProperties.cs](Common/Orders/TradingTechnologiesOrderProperties.cs)
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs](Engine/TransactionHandlers/BrokerageTransactionHandler.cs)
- [Tests/Algorithm/AlgorithmLiveTradingTests.cs](Tests/Algorithm/AlgorithmLiveTradingTests.cs)
- [Tests/Common/Brokerages/BloombergFixBrokerageModelTests.cs](Tests/Common/Brokerages/BloombergFixBrokerageModelTests.cs)
- [Tests/Common/Brokerages/BrokerageModelTests.cs](Tests/Common/Brokerages/BrokerageModelTests.cs)
- [Tests/Common/Brokerages/QuantBridgeBrokerageModelTests.cs](Tests/Common/Brokerages/QuantBridgeBrokerageModelTests.cs)
- [Tests/Common/Orders/FixOrderPropertiesTests.cs](Tests/Common/Orders/FixOrderPropertiesTests.cs)
- [Tests/Common/Orders/QuantBridgeOrderPropertiesTests.cs](Tests/Common/Orders/QuantBridgeOrderPropertiesTests.cs)
- [Tests/Engine/BrokerageTransactionHandlerTests/BrokerageTransactionHandlerTests.cs](Tests/Engine/BrokerageTransactionHandlerTests/BrokerageTransactionHandlerTests.cs)

</details>



## Purpose and Scope

This document describes the brokerage integration layer in LEAN, which provides a unified interface for connecting algorithms to both real brokerages (for live trading) and simulated brokerages (for backtesting). The brokerage integration layer handles order placement, execution, cash synchronization, and position management.

For details on specific brokerage implementations, see [Brokerage Architecture](#5.1). For order processing and transaction handling, see [Transaction Handling](#5.2). For fee calculation and order fill simulation, see [Fee, Fill and Slippage Models](#5.3).

The brokerage integration layer sits between the algorithm and the execution environment, ensuring that algorithms can run identically in both backtesting and live trading with minimal configuration changes.

---

## Core Architecture

### IBrokerage Interface

The `IBrokerage` interface defines the contract that all brokerage implementations must fulfill [Common/Interfaces/IBrokerage.cs:26-30](). It provides methods for:
- Connection management (`Connect()`, `Disconnect()`, `IsConnected`) [Common/Interfaces/IBrokerage.cs:86-137]()
- Order operations (`PlaceOrder()`, `UpdateOrder()`, `CancelOrder()`, `GetOpenOrders()`) [Common/Interfaces/IBrokerage.cs:91-127]()
- Account data (`GetAccountHoldings()`, `GetCashBalance()`) [Common/Interfaces/IBrokerage.cs:96-106]()
- Event notifications (order status changes, account updates, option assignments) [Common/Interfaces/IBrokerage.cs:33-79]()

**Brokerage Class Hierarchy**
```mermaid
graph TB
    subgraph "IBrokerage Interface"
        IBrokerage["IBrokerage<br/>(Interface)"]
    end
    
    subgraph "Base Implementation"
        Brokerage["Brokerage<br/>(Abstract Base Class)"]
    end
    
    subgraph "Backtesting"
        BacktestingBrokerage["BacktestingBrokerage"]
        BacktestingBrokerageFactory["BacktestingBrokerageFactory"]
    end
    
    subgraph "Live Trading"
        LiveBrokerages["Live Brokerage Implementations<br/>(IB, GDAX, Oanda, etc.)"]
        BrokerageFactories["IBrokerageFactory Implementations"]
    end
    
    subgraph "Transaction Layer"
        BrokerageTransactionHandler["BrokerageTransactionHandler"]
    end
    
    subgraph "Setup Layer"
        BrokerageSetupHandler["BrokerageSetupHandler<br/>(Live Trading)"]
        BacktestingSetupHandler["BacktestingSetupHandler<br/>(Backtesting)"]
    end
    
    IBrokerage --> Brokerage
    Brokerage --> BacktestingBrokerage
    Brokerage --> LiveBrokerages
    
    BacktestingBrokerageFactory -.creates.-> BacktestingBrokerage
    BrokerageFactories -.creates.-> LiveBrokerages
    
    BrokerageTransactionHandler --> IBrokerage
```

**Sources**: [Brokerages/Brokerage.cs:39-150](), [Common/Interfaces/IBrokerage.cs:26-161](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-54]()

### Event-Driven Architecture

The brokerage layer uses an event-driven architecture to communicate state changes back to the engine:

| Event | Purpose | Handler |
|-------|---------|---------|
| `OrdersStatusChanged` | Notifies when order status changes (filled, cancelled, etc.) | `BrokerageTransactionHandler.HandleOrderEvents()` [Brokerages/Brokerage.cs:61]() |
| `AccountChanged` | Notifies of cash balance or position changes | `BrokerageTransactionHandler.HandleAccountChanged()` [Brokerages/Brokerage.cs:94]() |
| `OptionPositionAssigned` | Notifies of option assignment | `BrokerageTransactionHandler.HandlePositionAssigned()` [Brokerages/Brokerage.cs:74]() |
| `OptionNotification` | Notifies of option position changes | `BrokerageTransactionHandler.HandleOptionNotification()` [Brokerages/Brokerage.cs:79]() |
| `OrderIdChanged` | Notifies when brokerage order ID changes | `BrokerageTransactionHandler.HandlerBrokerageOrderIdChangedEvent()` [Brokerages/Brokerage.cs:56]() |
| `OrderUpdated` | Notifies of order parameter updates (e.g., trailing stop price) | `BrokerageTransactionHandler.HandleOrderUpdated()` [Brokerages/Brokerage.cs:69]() |
| `NewBrokerageOrderNotification` | Notifies of externally placed orders | `BrokerageTransactionHandler.HandleNewBrokerageSideOrder()` [Brokerages/Brokerage.cs:84]() |
| `DelistingNotification` | Notifies of security delistings | `BrokerageTransactionHandler.HandleDelistingNotification()` [Brokerages/Brokerage.cs:89]() |
| `Message` | General brokerage messages (errors, warnings) | Algorithm's `IBrokerageMessageHandler` [Brokerages/Brokerage.cs:99]() |

**Sources**: [Brokerages/Brokerage.cs:56-99](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-126]()

---

## Backtesting vs Live Trading

### Brokerage Initialization Flow

```mermaid
sequenceDiagram
    participant Setup as ISetupHandler
    participant Factory as IBrokerageFactory
    participant Brokerage as IBrokerage
    participant Algorithm as IAlgorithm
    participant TransHandler as BrokerageTransactionHandler
    
    Note over Setup: CreateBrokerage() called
    
    alt Backtesting
        Setup->>Factory: BacktestingBrokerageFactory
        Factory->>Brokerage: new BacktestingBrokerage(algorithm)
        Note over Brokerage: Always connected<br/>Simulates fills<br/>No real broker interaction
    else Live Trading
        Setup->>Factory: Resolve from Composer<br/>based on job.Brokerage
        Factory->>Brokerage: CreateBrokerage(liveJob, algorithm)
        Brokerage->>Brokerage: Connect()
        Note over Brokerage: Real broker connection<br/>Load cash & holdings<br/>Sync account state
        Brokerage->>Algorithm: GetCashBalance()
        Brokerage->>Algorithm: GetAccountHoldings()
        Brokerage->>Algorithm: GetOpenOrders()
    end
    
    Setup->>TransHandler: Initialize(algorithm, brokerage, resultHandler)
    TransHandler->>Brokerage: Subscribe to events<br/>(OrdersStatusChanged, AccountChanged, etc.)
```

**Sources**: [Brokerages/Brokerage.cs:39-150](), [Common/Interfaces/IBrokerage.cs:26-161](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-126]()

### BacktestingBrokerage Characteristics

The `BacktestingBrokerage` class simulates a brokerage for backtesting:

- **Always Connected**: The `IsConnected` property always returns `true`.
- **Local Order Management**: Maintains active orders and processes scans for simulation fills.
- **Account State**: Retrieves account holdings and cash balance directly from the algorithm's portfolio.
- **Order Placement**: Fires initial submission notifications upon placing valid orders.

**Sources**: [Brokerages/Brokerage.cs:39-150](), [Common/Interfaces/IBrokerage.cs:26-161]()

---

## Transaction Handler Integration

### BrokerageTransactionHandler Overview

The `BrokerageTransactionHandler` serves as the intermediary between the algorithm and the brokerage, managing order lifecycle and concurrent processing [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-44]().

**Transaction Entity Mapping**
```mermaid
graph TB
    subgraph "Algorithm Layer"
        Algorithm["QCAlgorithm"]
        Transactions["SecurityTransactionManager"]
    end
    
    subgraph "Transaction Handler"
        BTH["BrokerageTransactionHandler"]
        ProcessingThreads["OrderRequestProcessingPool"]
        
        CompleteOrders["_completeOrders<br/>ConcurrentDictionary&lt;int, Order&gt;"]
        OpenOrders["_openOrders<br/>ConcurrentDictionary&lt;int, OpenOrderState&gt;"]
        OrderTickets["_completeOrderTickets<br/>ConcurrentDictionary&lt;int, OrderTicket&gt;"]
    end
    
    subgraph "Brokerage Layer"
        Brokerage["IBrokerage"]
    end
    
    Algorithm --> Transactions
    Transactions --> BTH
    BTH --> ProcessingThreads
    ProcessingThreads --> Brokerage
    
    BTH --> CompleteOrders
    BTH --> OpenOrders
    BTH --> OrderTickets
    
    Brokerage -.OrdersStatusChanged.-> BTH
    Brokerage -.AccountChanged.-> BTH
```

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-152]()

### Order Processing Pipeline

The order processing pipeline handles requests via thread-safe queues to ensure orderly execution.

```mermaid
sequenceDiagram
    participant Algo as QCAlgorithm
    participant Handler as BrokerageTransactionHandler
    participant Thread as OrderRequestProcessingPool
    participant Broker as IBrokerage
    
    Algo->>Handler: Process(SubmitOrderRequest)
    Handler->>Handler: Create OrderTicket
    
    alt Valid Order
        Handler->>Thread: Enqueue request
        Handler->>Algo: Return OrderTicket (Status: New)
        
        Thread->>Handler: HandleOrderRequest()
        Handler->>Broker: PlaceOrder(order)
        Broker-->>Handler: OrderEvent (Status: Submitted)
        Handler->>Algo: OnOrderEvent(submitted)
        
        Note over Broker: Order fills in market
        Broker-->>Handler: OrderEvent (Status: Filled)
        Handler->>Handler: Update order state
        Handler->>Algo: OnOrderEvent(filled)
    else Invalid Order
        Handler->>Algo: Return OrderTicket (Status: Invalid)
    end
```

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-152]()

---

## Cash Synchronization

### Live Trading Cash Sync

The `Brokerage` base class and `BrokerageTransactionHandler` provide automatic cash synchronization for live trading:

**Cash Sync Logic**:
- **Daily Sync**: Typically scheduled around 7:45 AM New York time [Brokerages/Brokerage.cs:41-42]().
- **Fill Safety**: Tracks `_lastFillTimeTicks` to prevent synchronization collisions during heavy fill activity [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:69]().
- **Failure Handling**: Tracks `_failedCashSyncAttempts` to limit repetitive failed synchronization calls [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:71-72]().
- **Reentrance Guard**: Employs `_performCashSyncReentranceGuard` to avoid overlapping cash updates [Brokerages/Brokerage.cs:44]().

**Sources**: [Brokerages/Brokerage.cs:41-47](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:68-73]()

---

## Order State Management

### Order Lifecycle Collections

The `BrokerageTransactionHandler` maintains primary thread-safe collections for order tracking:

| Collection | Type | Purpose |
|------------|------|---------|
| `_completeOrders` | `ConcurrentDictionary<int, Order>` | Permanent storage for all processed orders [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:93]() |
| `_openOrders` | `ConcurrentDictionary<int, OpenOrderState>` | Tracks orders with active status (New, Submitted, PartiallyFilled, etc.) [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:99]() |
| `_completeOrderTickets` | `ConcurrentDictionary<int, OrderTicket>` | Holds tickets used by the algorithm to reference or modify/cancel orders [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:106]() |

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:87-107]()

### Order Cleanup

The transaction handler monitors processed order counts using `_totalOrderCount` to keep track of overall processing metrics [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:58-59]().

---

## Key Classes and Interfaces

### Core Brokerage Types

| Type | Purpose | Location |
|------|---------|----------|
| `IBrokerage` | Interface defining standard brokerage methods and events | [Common/Interfaces/IBrokerage.cs:29-160]() |
| `Brokerage` | Abstract base class providing common logging and event invocation | [Brokerages/Brokerage.cs:39-40]() |

### Transaction Handler Types

| Type | Purpose | Location |
|------|---------|----------|
| `BrokerageTransactionHandler` | Manages order requests, threading queues, and order event lifecycles | [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-44]() |
| `OrderEvent` | Represents status changes, fills, or rejections of orders | [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:87]() |
| `OrderTicket` | Algorithm-facing reference handle for active order controls | [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:106]() |

**Sources**: [Common/Interfaces/IBrokerage.cs:29-160](), [Brokerages/Brokerage.cs:39-40](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-107]()

---

# Page: Brokerage Architecture

# Brokerage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/EuropeanOptionsCannotBeExercisedBeforeExpiryRegressionAlgorithm.cs](Algorithm.CSharp/EuropeanOptionsCannotBeExercisedBeforeExpiryRegressionAlgorithm.cs)
- [Algorithm.CSharp/HistoryProviderManagerRegressionAlgorithm.cs](Algorithm.CSharp/HistoryProviderManagerRegressionAlgorithm.cs)
- [Algorithm.CSharp/InteractiveBrokersBrokerageDisablesIndexOptionsExerciseRegressionAlgorithm.cs](Algorithm.CSharp/InteractiveBrokersBrokerageDisablesIndexOptionsExerciseRegressionAlgorithm.cs)
- [Algorithm.CSharp/OrderTicketDemoAlgorithm.cs](Algorithm.CSharp/OrderTicketDemoAlgorithm.cs)
- [Algorithm.CSharp/SplitEquityRegressionAlgorithm.cs](Algorithm.CSharp/SplitEquityRegressionAlgorithm.cs)
- [Algorithm.CSharp/StopLimitOrderRegressionAlgorithm.cs](Algorithm.CSharp/StopLimitOrderRegressionAlgorithm.cs)
- [Algorithm.CSharp/TradeStationBrokerageTradeWithOutsideRegularMarketHoursParameter.cs](Algorithm.CSharp/TradeStationBrokerageTradeWithOutsideRegularMarketHoursParameter.cs)
- [Algorithm.CSharp/UpdateOrderLiveTestAlgorithm.cs](Algorithm.CSharp/UpdateOrderLiveTestAlgorithm.cs)
- [Algorithm.CSharp/UpdateOrderRegressionAlgorithm.cs](Algorithm.CSharp/UpdateOrderRegressionAlgorithm.cs)
- [Algorithm.Python/OrderTicketDemoAlgorithm.py](Algorithm.Python/OrderTicketDemoAlgorithm.py)
- [Algorithm.Python/StopLimitOrderRegressionAlgorithm.py](Algorithm.Python/StopLimitOrderRegressionAlgorithm.py)
- [Api/QuantConnect.Api.csproj](Api/QuantConnect.Api.csproj)
- [Brokerages/Authentication/LeanOAuthTokenHandler.cs](Brokerages/Authentication/LeanOAuthTokenHandler.cs)
- [Brokerages/Authentication/LeanTokenCredentials.cs](Brokerages/Authentication/LeanTokenCredentials.cs)
- [Brokerages/Authentication/LeanTokenHandler.cs](Brokerages/Authentication/LeanTokenHandler.cs)
- [Brokerages/Authentication/OAuthTokenRequest.cs](Brokerages/Authentication/OAuthTokenRequest.cs)
- [Brokerages/Backtesting/BacktestingBrokerage.cs](Brokerages/Backtesting/BacktestingBrokerage.cs)
- [Brokerages/BrokerageMultiWebSocketSubscriptionManager.cs](Brokerages/BrokerageMultiWebSocketSubscriptionManager.cs)
- [Brokerages/QuantConnect.Brokerages.csproj](Brokerages/QuantConnect.Brokerages.csproj)
- [Brokerages/SymbolPropertiesDatabaseSymbolMapper.cs](Brokerages/SymbolPropertiesDatabaseSymbolMapper.cs)
- [Brokerages/WebSocketClientWrapper.cs](Brokerages/WebSocketClientWrapper.cs)
- [Common/Brokerages/BinanceBrokerageModel.cs](Common/Brokerages/BinanceBrokerageModel.cs)
- [Common/Brokerages/BinanceUSBrokerageModel.cs](Common/Brokerages/BinanceUSBrokerageModel.cs)
- [Common/Brokerages/BitfinexBrokerageModel.cs](Common/Brokerages/BitfinexBrokerageModel.cs)
- [Common/Brokerages/DefaultBrokerageModel.cs](Common/Brokerages/DefaultBrokerageModel.cs)
- [Common/Brokerages/ExanteBrokerageModel.cs](Common/Brokerages/ExanteBrokerageModel.cs)
- [Common/Brokerages/FTXBrokerageModel.cs](Common/Brokerages/FTXBrokerageModel.cs)
- [Common/Brokerages/FTXUSBrokerageModel.cs](Common/Brokerages/FTXUSBrokerageModel.cs)
- [Common/Brokerages/FxcmBrokerageModel.cs](Common/Brokerages/FxcmBrokerageModel.cs)
- [Common/Brokerages/GDAXBrokerageModel.cs](Common/Brokerages/GDAXBrokerageModel.cs)
- [Common/Brokerages/InteractiveBrokersBrokerageModel.cs](Common/Brokerages/InteractiveBrokersBrokerageModel.cs)
- [Common/Brokerages/InteractiveBrokersFixModel.cs](Common/Brokerages/InteractiveBrokersFixModel.cs)
- [Common/Brokerages/KrakenBrokerageModel.cs](Common/Brokerages/KrakenBrokerageModel.cs)
- [Common/Brokerages/OandaBrokerageModel.cs](Common/Brokerages/OandaBrokerageModel.cs)
- [Common/Brokerages/SamcoBrokerageModel.cs](Common/Brokerages/SamcoBrokerageModel.cs)
- [Common/Brokerages/TDAmeritradeBrokerageModel.cs](Common/Brokerages/TDAmeritradeBrokerageModel.cs)
- [Common/Brokerages/TastytradeBrokerageModel.cs](Common/Brokerages/TastytradeBrokerageModel.cs)
- [Common/Brokerages/TradeStationBrokerageModel.cs](Common/Brokerages/TradeStationBrokerageModel.cs)
- [Common/Brokerages/TradierBrokerageModel.cs](Common/Brokerages/TradierBrokerageModel.cs)
- [Common/Brokerages/TradingTechnologiesBrokerageModel.cs](Common/Brokerages/TradingTechnologiesBrokerageModel.cs)
- [Common/Brokerages/WebullBrokerageModel.cs](Common/Brokerages/WebullBrokerageModel.cs)
- [Common/Brokerages/ZerodhaBrokerageModel.cs](Common/Brokerages/ZerodhaBrokerageModel.cs)
- [Common/Data/Auxiliary/CorporateFactorProvider.cs](Common/Data/Auxiliary/CorporateFactorProvider.cs)
- [Common/Data/Auxiliary/MappingContractFactorProvider.cs](Common/Data/Auxiliary/MappingContractFactorProvider.cs)
- [Common/Data/DataQueueHandlerSubscriptionManager.cs](Common/Data/DataQueueHandlerSubscriptionManager.cs)
- [Common/Data/EventBasedDataQueueHandlerSubscriptionManager.cs](Common/Data/EventBasedDataQueueHandlerSubscriptionManager.cs)
- [Common/Messages/Messages.Brokerages.cs](Common/Messages/Messages.Brokerages.cs)
- [Common/Orders/Fees/BitfinexFeeModel.cs](Common/Orders/Fees/BitfinexFeeModel.cs)
- [Common/Orders/Fees/FTXFeeModel.cs](Common/Orders/Fees/FTXFeeModel.cs)
- [Common/Orders/Fees/FTXUSFeeModel.cs](Common/Orders/Fees/FTXUSFeeModel.cs)
- [Common/Orders/Fees/TradeStationFeeModel.cs](Common/Orders/Fees/TradeStationFeeModel.cs)
- [Common/Orders/Fees/WebullFeeModel.cs](Common/Orders/Fees/WebullFeeModel.cs)
- [Common/Orders/Fills/EquityFillModel.cs](Common/Orders/Fills/EquityFillModel.cs)
- [Common/Orders/Fills/Fill.cs](Common/Orders/Fills/Fill.cs)
- [Common/Orders/Fills/FillModel.cs](Common/Orders/Fills/FillModel.cs)
- [Common/Orders/Fills/FillModelParameters.cs](Common/Orders/Fills/FillModelParameters.cs)
- [Common/Orders/Fills/IFillModel.cs](Common/Orders/Fills/IFillModel.cs)
- [Common/Orders/Fills/ImmediateFillModel.cs](Common/Orders/Fills/ImmediateFillModel.cs)
- [Common/Orders/Fills/LatestPriceFillModel.cs](Common/Orders/Fills/LatestPriceFillModel.cs)
- [Common/Orders/GroupOrderCacheManager.cs](Common/Orders/GroupOrderCacheManager.cs)
- [Common/Orders/OrderEvent.cs](Common/Orders/OrderEvent.cs)
- [Common/Orders/OrderJsonConverter.cs](Common/Orders/OrderJsonConverter.cs)
- [Common/Orders/OrderUpdateEvent.cs](Common/Orders/OrderUpdateEvent.cs)
- [Common/Orders/ReadOrdersResponseJsonConverter.cs](Common/Orders/ReadOrdersResponseJsonConverter.cs)
- [Common/Orders/Serialization/SerializedOrderEvent.cs](Common/Orders/Serialization/SerializedOrderEvent.cs)
- [Common/Orders/TradeStationOrderProperties.cs](Common/Orders/TradeStationOrderProperties.cs)
- [Common/Orders/TradierOrderProperties.cs](Common/Orders/TradierOrderProperties.cs)
- [Common/Orders/WebullOrderProperties.cs](Common/Orders/WebullOrderProperties.cs)
- [Common/Securities/Equity/EquityExchange.cs](Common/Securities/Equity/EquityExchange.cs)
- [Common/Securities/Forex/ForexExchange.cs](Common/Securities/Forex/ForexExchange.cs)
- [Common/Securities/Volatility/BaseVolatilityModel.cs](Common/Securities/Volatility/BaseVolatilityModel.cs)
- [Common/Securities/Volatility/IVolatilityModel.cs](Common/Securities/Volatility/IVolatilityModel.cs)
- [Common/Securities/Volatility/RelativeStandardDeviationVolatilityModel.cs](Common/Securities/Volatility/RelativeStandardDeviationVolatilityModel.cs)
- [Common/Securities/Volatility/StandardDeviationOfReturnsVolatilityModel.cs](Common/Securities/Volatility/StandardDeviationOfReturnsVolatilityModel.cs)
- [Common/Util/CircularQueue.cs](Common/Util/CircularQueue.cs)
- [Compression/QuantConnect.Compression.csproj](Compression/QuantConnect.Compression.csproj)
- [Configuration/QuantConnect.Configuration.csproj](Configuration/QuantConnect.Configuration.csproj)
- [Engine/Results/Analysis/Analyses/OrderResponseErrorsAnalyses/BrokerageModelRefusedToUpdateOrderOrderResponseErrorAnalysis.cs](Engine/Results/Analysis/Analyses/OrderResponseErrorsAnalyses/BrokerageModelRefusedToUpdateOrderOrderResponseErrorAnalysis.cs)
- [Logging/QuantConnect.Logging.csproj](Logging/QuantConnect.Logging.csproj)
- [Messaging/QuantConnect.Messaging.csproj](Messaging/QuantConnect.Messaging.csproj)
- [Queues/QuantConnect.Queues.csproj](Queues/QuantConnect.Queues.csproj)
- [Tests/Brokerages/Authentication/AccessTokenMetaDataResponseTests.cs](Tests/Brokerages/Authentication/AccessTokenMetaDataResponseTests.cs)
- [Tests/Brokerages/Authentication/LeanOAuthTokenHandlerTests.cs](Tests/Brokerages/Authentication/LeanOAuthTokenHandlerTests.cs)
- [Tests/Brokerages/Authentication/TokenHandlerTests.cs](Tests/Brokerages/Authentication/TokenHandlerTests.cs)
- [Tests/Brokerages/BaseOrderTestParameters.cs](Tests/Brokerages/BaseOrderTestParameters.cs)
- [Tests/Brokerages/BrokerageMultiWebSocketSubscriptionManagerTests.cs](Tests/Brokerages/BrokerageMultiWebSocketSubscriptionManagerTests.cs)
- [Tests/Brokerages/ComboLimitOrderTestParameters.cs](Tests/Brokerages/ComboLimitOrderTestParameters.cs)
- [Tests/Brokerages/SymbolPropertiesDatabaseSymbolMapperTests.cs](Tests/Brokerages/SymbolPropertiesDatabaseSymbolMapperTests.cs)
- [Tests/Brokerages/TestHelpers.cs](Tests/Brokerages/TestHelpers.cs)
- [Tests/Brokerages/TradeStation/TradeStationBrokerageModelTests.cs](Tests/Brokerages/TradeStation/TradeStationBrokerageModelTests.cs)
- [Tests/Common/Brokerages/BinanceBrokerageModelTests.cs](Tests/Common/Brokerages/BinanceBrokerageModelTests.cs)
- [Tests/Common/Brokerages/BitfinexBrokerageModelTests.cs](Tests/Common/Brokerages/BitfinexBrokerageModelTests.cs)
- [Tests/Common/Brokerages/FTXBrokerageModelTests.cs](Tests/Common/Brokerages/FTXBrokerageModelTests.cs)
- [Tests/Common/Brokerages/InteractiveBrokersBrokerageModelTests.cs](Tests/Common/Brokerages/InteractiveBrokersBrokerageModelTests.cs)
- [Tests/Common/Brokerages/InteractiveBrokersFixModelTests.cs](Tests/Common/Brokerages/InteractiveBrokersFixModelTests.cs)
- [Tests/Common/Brokerages/KrakenBrokerageModelTests.cs](Tests/Common/Brokerages/KrakenBrokerageModelTests.cs)
- [Tests/Common/Brokerages/TastytradeBrokerageModelTests.cs](Tests/Common/Brokerages/TastytradeBrokerageModelTests.cs)
- [Tests/Common/Brokerages/TradierBrokerageModelTests.cs](Tests/Common/Brokerages/TradierBrokerageModelTests.cs)
- [Tests/Common/Brokerages/WebullBrokerageModelTests.cs](Tests/Common/Brokerages/WebullBrokerageModelTests.cs)
- [Tests/Common/Data/DataQueueHandlerSubscriptionManagerTests.cs](Tests/Common/Data/DataQueueHandlerSubscriptionManagerTests.cs)
- [Tests/Common/Orders/Fees/FTXFeeTests.cs](Tests/Common/Orders/Fees/FTXFeeTests.cs)
- [Tests/Common/Orders/Fees/WebullFeeModelTests.cs](Tests/Common/Orders/Fees/WebullFeeModelTests.cs)
- [Tests/Common/Orders/Fills/BackwardsCompatibilityFillModelsTests.cs](Tests/Common/Orders/Fills/BackwardsCompatibilityFillModelsTests.cs)
- [Tests/Common/Orders/Fills/ImmediateFillModelTests.cs](Tests/Common/Orders/Fills/ImmediateFillModelTests.cs)
- [Tests/Common/Orders/Fills/LatestPriceFillModelTests.cs](Tests/Common/Orders/Fills/LatestPriceFillModelTests.cs)
- [Tests/Common/Orders/OrderEventTests.cs](Tests/Common/Orders/OrderEventTests.cs)
- [Tests/Common/Orders/OrderJsonConverterTests.cs](Tests/Common/Orders/OrderJsonConverterTests.cs)
- [Tests/Common/Securities/ProcessVolatilityHistoryRequirementsTests.cs](Tests/Common/Securities/ProcessVolatilityHistoryRequirementsTests.cs)
- [Tests/Common/Securities/RelativeStandardDeviationVolatilityModelTests.cs](Tests/Common/Securities/RelativeStandardDeviationVolatilityModelTests.cs)
- [Tests/Common/Securities/StandardDeviationOfReturnsVolatilityModelTests.cs](Tests/Common/Securities/StandardDeviationOfReturnsVolatilityModelTests.cs)

</details>



The brokerage architecture in LEAN provides the integration layer between algorithms and actual brokerage connections or backtesting simulators. The `IBrokerage` interface [Common/Interfaces/IBrokerage.cs:28-162]() defines how orders are submitted to brokerages, how account holdings and cash balances are retrieved, and how order status updates are communicated back to the algorithm via order events. This document details the brokerage integration architecture, covering `IBrokerage`, the abstract `Brokerage` base class, `IBrokerageFactory`, `BacktestingBrokerage`, live brokerage models, and transaction handler integration.

## 1. Brokerage System Architecture & Code Entities

The brokerage system bridges high-level strategy code with lower-level execution conduits. Below is a diagram bridging the conceptual system components to their concrete C# code entities within the codebase.

**Diagram: Natural Language Space to Code Entity Space - Brokerage Subsystem**

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        Algo["Algorithm Execution"]
        TransLayer["Order Transaction Processing"]
        BrokerageLayer["Brokerage Execution Layer"]
        ModelLayer["Brokerage Rules & Constraints"]
    end

    subgraph "CodeEntitySpace"
        QCAlgo["QCAlgorithm<br/>(Algorithm.CSharp / Algorithm.Python)"]
        TransHandler["BrokerageTransactionHandler<br/>[Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-224]()"]
        IBrokerageInt["IBrokerage Interface<br/>[Common/Interfaces/IBrokerage.cs:28-162]()"]
        BrokerageBase["Brokerage Base Class<br/>[Brokerages/Brokerage.cs:34-544]()"]
        BacktestBrokerage["BacktestingBrokerage<br/>[Brokerages/Backtesting/BacktestingBrokerage.cs:34-782]()"]
        BrokerageModel["IBrokerageModel / DefaultBrokerageModel<br/>[Common/Brokerages/DefaultBrokerageModel.cs:39-407]()"]
    end

    Algo --> QCAlgo
    QCAlgo --> TransLayer
    TransLayer --> TransHandler
    TransHandler --> BrokerageLayer
    BrokerageLayer --> IBrokerageInt
    IBrokerageInt -.-> BrokerageBase
    BrokerageBase -.-> BacktestBrokerage
    ModelLayer --> BrokerageModel
```

Sources:
- [Common/Interfaces/IBrokerage.cs:28-162]()
- [Brokerages/Brokerage.cs:34-544]()
- [Brokerages/Backtesting/BacktestingBrokerage.cs:34-782]()
- [Common/Brokerages/DefaultBrokerageModel.cs:39-407]()

---

## 2. The `IBrokerage` Interface and `Brokerage` Base Class

The `IBrokerage` interface establishes the mandatory contract for all brokerage implementations in LEAN. It defines properties for connection state, concurrency handling, and base currencies, along with methods for order lifecycle management and portfolio queries.

**Diagram: IBrokerage Interface Members**

```mermaid
classDiagram
    class IBrokerage {
        <<interface>>
        +string Name
        +bool IsConnected
        +bool ConcurrencyEnabled
        +string AccountBaseCurrency
        +void Connect()
        +void Disconnect()
        +bool PlaceOrder(Order order)
        +bool UpdateOrder(Order order)
        +bool CancelOrder(Order order)
        +List~Order~ GetOpenOrders()
        +List~Holding~ GetAccountHoldings()
        +List~CashAmount~ GetCashBalance()
        +event EventHandler~OrderEvent~ OrdersStatusChanged
        +event EventHandler~AccountEvent~ AccountChanged
        +event EventHandler~BrokerageMessageEvent~ Message
    }
```

Sources:
- [Common/Interfaces/IBrokerage.cs:28-162]()
- [Brokerages/Brokerage.cs:34-544]()

### Core Responsibilities
- **Connection Management**: `Connect()`, `Disconnect()`, and boolean property `IsConnected` [Common/Interfaces/IBrokerage.cs:33-118]().
- **Order Management**: `PlaceOrder(Order order)`, `UpdateOrder(Order order)`, and `CancelOrder(Order order)` [Common/Interfaces/IBrokerage.cs:125-139]().
- **Account Data Retrieval**: `GetOpenOrders()`, `GetAccountHoldings()`, and `GetCashBalance()` [Common/Interfaces/IBrokerage.cs:145-157]().
- **Event Dispatching**: Firing `OrdersStatusChanged` [Common/Interfaces/IBrokerage.cs:64-64](), `AccountChanged` [Common/Interfaces/IBrokerage.cs:101-101](), and `Message` [Common/Interfaces/IBrokerage.cs:106-106]() events when external or internal states mutate.

Sources:
- [Common/Interfaces/IBrokerage.cs:28-162]()
- [Brokerages/Brokerage.cs:34-544]()

---

## 3. Backtesting and Simulation Brokerages

The `BacktestingBrokerage` class provides a simulated execution environment during backtests [Brokerages/Backtesting/BacktestingBrokerage.cs:34-38](). It interacts directly with the algorithm's transaction and portfolio components without dispatching network calls.

**Diagram: BacktestingBrokerage Code Entity Mapping**

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        SimulatedExec["Simulated Order Execution"]
        PendingQueue["Pending Order Scan Loop"]
    end

    subgraph "CodeEntitySpace"
        BTBrokerage["BacktestingBrokerage<br/>[Brokerages/Backtesting/BacktestingBrokerage.cs:34-782]()"]
        PlaceMethod["PlaceOrder(Order order)<br/>[Brokerages/Backtesting/BacktestingBrokerage.cs:124-151]()"]
        ScanMethod["Scan()<br/>[Brokerages/Backtesting/BacktestingBrokerage.cs:260-310]()"]
        OrderEvt["OnOrderEvent(OrderEvent)<br/>[Common/Orders/OrderEvent.cs:26-215]()"]
    end

    SimulatedExec --> BTBrokerage
    BTBrokerage --> PlaceMethod
    BTBrokerage --> ScanMethod
    ScanMethod --> OrderEvt
```

### Key Characteristics of `BacktestingBrokerage`
- **Connection Status**: `IsConnected` always returns `true` [Brokerages/Backtesting/BacktestingBrokerage.cs:82-88]().
- **Pending Order Tracking**: When `PlaceOrder(Order order)` is invoked, the order is registered as pending (`_pending`) and an initial `OrderStatus.Submitted` `OrderEvent` is fired [Brokerages/Backtesting/BacktestingBrokerage.cs:124-151]().
- **Scan Loop**: The engine periodically executes `Scan()`, evaluating fill models against market data to transition orders into filled or canceled states.

Sources:
- [Brokerages/Backtesting/BacktestingBrokerage.cs:34-782]()
- [Common/Orders/OrderEvent.cs:26-215]()

---

## 4. Brokerage Models and Validation Rules

LEAN decouples the communication channel (`IBrokerage`) from trading rules (`IBrokerageModel`). Brokerage models govern constraints such as supported order types, leverage limits, fee models, and margin requirements.

| Brokerage Model Class | Supported Order Types / Features | Default Market Map |
|-----------------------|----------------------------------|--------------------|
| `DefaultBrokerageModel` | All order types (unrestricted) [Common/Brokerages/DefaultBrokerageModel.cs:39-407]() | Standard asset class mapping [Common/Brokerages/DefaultBrokerageModel.cs:44-57]() |
| `InteractiveBrokersBrokerageModel` | Market, Limit, Stop, TrailingStop, Combo, etc. [Common/Brokerages/InteractiveBrokersBrokerageModel.cs:86-100]() | USA equities/options, CME futures, Oanda forex [Common/Brokerages/InteractiveBrokersBrokerageModel.cs:50-61]() |
| `TradierBrokerageModel` | Limit, Market, StopMarket, StopLimit [Common/Brokerages/TradierBrokerageModel.cs:41-47]() | USA equity & options markets [Common/Brokerages/TradierBrokerageModel.cs:87-94]() |

### Order Validation Flow
Before any order reaches `IBrokerage.PlaceOrder()`, the transaction subsystem queries the brokerage model via `CanSubmitOrder`:
- **Security Type Validation**: Ensures the brokerage supports the given `SecurityType` [Common/Messages/Messages.Brokerages.cs:60-64]().
- **Order Size & Limits**: Validates minimum order sizes, quote currency limits, and short-selling rules [Common/Messages/Messages.Brokerages.cs:85-102]().
- **Contingency Checks**: Verifies if advanced order types (OCO, OTO) are supported by the target venue [Common/Messages/Messages.Brokerages.cs:115-131]().

Sources:
- [Common/Brokerages/DefaultBrokerageModel.cs:39-407]()
- [Common/Brokerages/InteractiveBrokersBrokerageModel.cs:33-168]()
- [Common/Brokerages/TradierBrokerageModel.cs:29-147]()
- [Common/Messages/Messages.Brokerages.cs:33-133]()

---

## 5. Integration with Transaction Handler

The `BrokerageTransactionHandler` orchestrates the flow of orders between `QCAlgorithm` and the active `IBrokerage` implementation.

```mermaid
sequenceDiagram
    participant Alg as QCAlgorithm
    participant TxH as BrokerageTransactionHandler
    participant Brk as IBrokerage

    Alg->>TxH: Process(OrderRequest)
    TxH->>Brk: PlaceOrder(order)
    Brk-->>TxH: bool (success/failure)
    Note over Brk,TxH: Brokerage Emits Asynchronous Event
    Brk->>TxH: OrdersStatusChanged(List~OrderEvent~)
    TxH->>Alg: OnOrderEvent(OrderEvent)
```

### Integration Mechanics
- **Event Subscription**: The transaction handler subscribes to `IBrokerage.OrdersStatusChanged` upon initialization.
- **Queue Management**: Incoming order requests are queued in `_orderRequestQueues` and processed sequentially or concurrently depending on `IBrokerage.ConcurrencyEnabled` [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-224]().
- **State Synchronization**: Open orders, cash balances, and holdings are periodically reconciled against the brokerage endpoints.

Sources:
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-224]()
- [Common/Interfaces/IBrokerage.cs:28-162]()

---

# Page: Transaction Handling

# Transaction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/IndicatorVolatilityModelAlgorithm.cs](Algorithm.CSharp/IndicatorVolatilityModelAlgorithm.cs)
- [Algorithm.CSharp/ScaledRawDataNormalizationModeNotAllowedSecuritiesAlgorithm.cs](Algorithm.CSharp/ScaledRawDataNormalizationModeNotAllowedSecuritiesAlgorithm.cs)
- [Algorithm.Python/IndicatorVolatilityModelAlgorithm.py](Algorithm.Python/IndicatorVolatilityModelAlgorithm.py)
- [Brokerages/Brokerage.cs](Brokerages/Brokerage.cs)
- [Common/Brokerages/BloombergFixBrokerageModel.cs](Common/Brokerages/BloombergFixBrokerageModel.cs)
- [Common/Brokerages/BrokerageExtensions.cs](Common/Brokerages/BrokerageExtensions.cs)
- [Common/Brokerages/CharlesSchwabBrokerageModel.cs](Common/Brokerages/CharlesSchwabBrokerageModel.cs)
- [Common/Brokerages/QuantBridgeBrokerageModel.cs](Common/Brokerages/QuantBridgeBrokerageModel.cs)
- [Common/Brokerages/TerminalLinkBrokerageModel.cs](Common/Brokerages/TerminalLinkBrokerageModel.cs)
- [Common/Data/Auxiliary/PriceScalingExtensions.cs](Common/Data/Auxiliary/PriceScalingExtensions.cs)
- [Common/Data/SubscriptionDataConfigExtensions.cs](Common/Data/SubscriptionDataConfigExtensions.cs)
- [Common/Interfaces/IBrokerage.cs](Common/Interfaces/IBrokerage.cs)
- [Common/Interfaces/IBrokerageCashSynchronizer.cs](Common/Interfaces/IBrokerageCashSynchronizer.cs)
- [Common/Orders/BloombergFixOrderProperties.cs](Common/Orders/BloombergFixOrderProperties.cs)
- [Common/Orders/BrokerageOrderIdChangedEvent.cs](Common/Orders/BrokerageOrderIdChangedEvent.cs)
- [Common/Orders/ContingentOrderExtensions.cs](Common/Orders/ContingentOrderExtensions.cs)
- [Common/Orders/FixOrderProperites.cs](Common/Orders/FixOrderProperites.cs)
- [Common/Orders/FixOrderProperties.cs](Common/Orders/FixOrderProperties.cs)
- [Common/Orders/GroupOrderExtensions.cs](Common/Orders/GroupOrderExtensions.cs)
- [Common/Orders/GroupOrderManager.cs](Common/Orders/GroupOrderManager.cs)
- [Common/Orders/LimitOrder.cs](Common/Orders/LimitOrder.cs)
- [Common/Orders/MarketOnCloseOrder.cs](Common/Orders/MarketOnCloseOrder.cs)
- [Common/Orders/MarketOnOpenOrder.cs](Common/Orders/MarketOnOpenOrder.cs)
- [Common/Orders/MarketOrder.cs](Common/Orders/MarketOrder.cs)
- [Common/Orders/Order.cs](Common/Orders/Order.cs)
- [Common/Orders/OrderTicket.cs](Common/Orders/OrderTicket.cs)
- [Common/Orders/QuantBridgeOrderProperties.cs](Common/Orders/QuantBridgeOrderProperties.cs)
- [Common/Orders/StopLimitOrder.cs](Common/Orders/StopLimitOrder.cs)
- [Common/Orders/StopMarketOrder.cs](Common/Orders/StopMarketOrder.cs)
- [Common/Orders/SubmitOrderRequest.cs](Common/Orders/SubmitOrderRequest.cs)
- [Common/Orders/TerminalLinkOrderProperties.cs](Common/Orders/TerminalLinkOrderProperties.cs)
- [Common/Orders/TradingTechnologiesOrderProperties.cs](Common/Orders/TradingTechnologiesOrderProperties.cs)
- [Common/Securities/IOrderProvider.cs](Common/Securities/IOrderProvider.cs)
- [Common/Securities/SecurityTransactionManager.cs](Common/Securities/SecurityTransactionManager.cs)
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs](Engine/TransactionHandlers/BrokerageTransactionHandler.cs)
- [Tests/Algorithm/AlgorithmLiveTradingTests.cs](Tests/Algorithm/AlgorithmLiveTradingTests.cs)
- [Tests/Brokerages/BrokerageTests.cs](Tests/Brokerages/BrokerageTests.cs)
- [Tests/Brokerages/LimitIfTouchedOrderTestParameters.cs](Tests/Brokerages/LimitIfTouchedOrderTestParameters.cs)
- [Tests/Brokerages/LimitOrderTestParameters.cs](Tests/Brokerages/LimitOrderTestParameters.cs)
- [Tests/Brokerages/MarketOnCloseOrderTestParameters.cs](Tests/Brokerages/MarketOnCloseOrderTestParameters.cs)
- [Tests/Brokerages/MarketOnOpenOrderTestParameters.cs](Tests/Brokerages/MarketOnOpenOrderTestParameters.cs)
- [Tests/Brokerages/MarketOrderTestParameters.cs](Tests/Brokerages/MarketOrderTestParameters.cs)
- [Tests/Brokerages/OrderProvider.cs](Tests/Brokerages/OrderProvider.cs)
- [Tests/Brokerages/OrderProviderTests.cs](Tests/Brokerages/OrderProviderTests.cs)
- [Tests/Brokerages/OrderTestParameters.cs](Tests/Brokerages/OrderTestParameters.cs)
- [Tests/Brokerages/StopLimitOrderTestParameters.cs](Tests/Brokerages/StopLimitOrderTestParameters.cs)
- [Tests/Brokerages/StopMarketOrderTestParameters.cs](Tests/Brokerages/StopMarketOrderTestParameters.cs)
- [Tests/Brokerages/TrailingStopOrderTestParameters.cs](Tests/Brokerages/TrailingStopOrderTestParameters.cs)
- [Tests/Common/Brokerages/BloombergFixBrokerageModelTests.cs](Tests/Common/Brokerages/BloombergFixBrokerageModelTests.cs)
- [Tests/Common/Brokerages/BrokerageModelTests.cs](Tests/Common/Brokerages/BrokerageModelTests.cs)
- [Tests/Common/Brokerages/QuantBridgeBrokerageModelTests.cs](Tests/Common/Brokerages/QuantBridgeBrokerageModelTests.cs)
- [Tests/Common/Orders/FixOrderPropertiesTests.cs](Tests/Common/Orders/FixOrderPropertiesTests.cs)
- [Tests/Common/Orders/QuantBridgeOrderPropertiesTests.cs](Tests/Common/Orders/QuantBridgeOrderPropertiesTests.cs)
- [Tests/Common/Securities/FakeOrderProcessor.cs](Tests/Common/Securities/FakeOrderProcessor.cs)
- [Tests/Engine/BrokerageTransactionHandlerTests/BrokerageTransactionHandlerTests.cs](Tests/Engine/BrokerageTransactionHandlerTests/BrokerageTransactionHandlerTests.cs)
- [Tests/Engine/DataFeeds/AlgorithmStub.cs](Tests/Engine/DataFeeds/AlgorithmStub.cs)

</details>



Transaction handling in LEAN is the process by which orders are managed from creation, through submission, execution, and finalization. This system is responsible for the reliable processing of all order requests, communication with brokerages, and tracking the full lifecycle of each transaction.

The transaction handling system acts as the bridge between the algorithm layer (`QCAlgorithm` / `SecurityTransactionManager`) and the brokerage interface (`IBrokerage` / `BrokerageTransactionHandler`). It ensures that orders are validated, submitted, updated, cancelled, and that all resulting events are properly tracked and communicated back to the algorithm via `OrderEvent` packets and `OrderTicket` instances.

---

## System Overview and Code Entities

### Transaction Handling System Architecture

The core classes involved in LEAN's transaction subsystem are defined across the engine and common namespaces. The following diagram maps natural language concepts to their precise code entities:

```mermaid
classDiagram
    class "QCAlgorithm" {
        +Transactions: SecurityTransactionManager
        +Securities: SecurityManager
        +Portfolio: SecurityPortfolioManager
        +Order(Symbol, decimal, IOrderProperties) OrderTicket
    }

    class "SecurityTransactionManager" {
        -_orderProcessor: IOrderProcessor
        +ProcessRequest(OrderRequest) OrderTicket
        +GetOrderById(int) Order
    }

    class "BrokerageTransactionHandler" {
        -_threadPool: OrderRequestProcessingPool
        -_completeOrders: ConcurrentDictionary~int, Order~
        -_openOrders: ConcurrentDictionary~int, OpenOrderState~
        -_completeOrderTickets: ConcurrentDictionary~int, OrderTicket~
        +Process(OrderRequest) OrderTicket
        +Initialize(IAlgorithm, IBrokerage, IResultHandler)
    }

    class "IBrokerage" {
        +PlaceOrder(Order) bool
        +UpdateOrder(Order) bool
        +CancelOrder(Order) bool
        +OrdersStatusChanged: EventHandler~List~OrderEvent~~
    }

    class "OrderTicket" {
        +OrderId: int
        +Status: OrderStatus
        +Symbol: Symbol
        +Quantity: decimal
        +AverageFillPrice: decimal
    }

    class "Order" {
        +Id: int
        +Symbol: Symbol
        +Type: OrderType
        +Status: OrderStatus
        +Quantity: decimal
        +Price: decimal
    }

    QCAlgorithm --> SecurityTransactionManager : "delegates requests to"
    SecurityTransactionManager --> BrokerageTransactionHandler : "processes via"
    BrokerageTransactionHandler --> IBrokerage : "invokes methods"
    BrokerageTransactionHandler --> Order : "manages state in"
    BrokerageTransactionHandler --> OrderTicket : "stores in"
    OrderTicket --> Order : "references"
```

Sources:
- [Algorithm/QCAlgorithm.Trading.cs:42-175]()
- [Common/Securities/SecurityTransactionManager.cs:31-190]()
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-159]()
- [Common/Orders/OrderTicket.cs:29-170]()
- [Common/Interfaces/IBrokerage.cs:34-148]()

---

## Order Types and Models

LEAN supports a comprehensive set of order types, each implemented as a subclass of the abstract `Order` base class.

| Order Type | Class Name | Description |
| :--- | :--- | :--- |
| **Market** | `MarketOrder` | Executes immediately at current market price. [Common/Orders/MarketOrder.cs:26-30]() |
| **Limit** | `LimitOrder` | Executes only at a specified limit price or better. [Common/Orders/LimitOrder.cs:26-32]() |
| **Stop Market** | `StopMarketOrder` | Triggers a market order once the stop price is breached. [Common/Orders/StopMarketOrder.cs:26-32]() |
| **Stop Limit** | `StopLimitOrder` | Triggers a limit order once the stop price is breached. [Common/Orders/StopLimitOrder.cs:26-32]() |
| **Market-on-Open** | `MarketOnOpenOrder` | Executes at the market open price. [Common/Orders/MarketOnOpenOrder.cs:26-30]() |
| **Market-on-Close** | `MarketOnCloseOrder` | Executes at the market close price. [Common/Orders/MarketOnCloseOrder.cs:26-30]() |

Each `Order` instance encapsulates core financial properties such as `Symbol`, `Quantity`, `Price`, `Status`, `Time`, and `Properties` (`IOrderProperties`), and provides methods for cloning and applying update requests [Common/Orders/Order.cs:31-163]().

Sources:
- [Common/Orders/Order.cs:31-163]()
- [Common/Orders/LimitOrder.cs:26-50]()
- [Common/Orders/StopMarketOrder.cs:26-35]()
- [Common/Orders/StopLimitOrder.cs:26-52]()
- [Tests/Engine/BrokerageTransactionHandlerTests/BrokerageTransactionHandlerTests.cs:74-94]()

---

## Order Flow and Processing Pipeline

### Request Pipeline

When an algorithm invokes an order method (e.g., `Algorithm.Order()`), the request flows through the transaction manager into the transaction handler pipeline.

```mermaid
flowchart TD
    subgraph "Algorithm Layer"
        A["QCAlgorithm.Order()"]
        B["SecurityTransactionManager.ProcessRequest()"]
        C["OrderTicket"]
    end

    subgraph "Transaction Handler Pipeline"
        D["BrokerageTransactionHandler.Process()"]
        E["OrderRequestProcessingPool"]
        F["Transaction Thread: Run()"]
        G["HandleOrderRequest()"]
        H["Brokerage.PlaceOrder()"]
    end

    subgraph "Brokerage Feedback"
        I["Brokerage.OnOrderEvent()"]
        J["BrokerageTransactionHandler.OnOrderStatusChanged()"]
        K["OrderEvent Processing"]
    end

    A --> B
    B --> D
    D --> E
    D --> C
    E -.-> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> C
```

Sources:
- [Common/Securities/SecurityTransactionManager.cs:187-200]()
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:238-327]()
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:767-787]()

---

## BrokerageTransactionHandler

The `BrokerageTransactionHandler` is the core engine component managing order execution, multi-threaded request queuing, and synchronization with brokerages [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-159]().

### Internal Collections and Queues

| Entity | Implementation Type | Purpose |
| :--- | :--- | :--- |
| `_threadPool` | `OrderRequestProcessingPool` | Worker threads processing order requests from a shared queue in order. [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:75-79]() |
| `_completeOrders` | `ConcurrentDictionary<int, Order>` | Permanent storage for all orders generated by the algorithm. [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:92-94]() |
| `_openOrders` | `ConcurrentDictionary<int, OpenOrderState>` | Cache of active open orders (`New`, `Submitted`, `PartiallyFilled`, `CancelPending`). [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:98-100]() |
| `_completeOrderTickets` | `ConcurrentDictionary<int, OrderTicket>` | Reference dictionary for algorithm-facing order tickets. [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:105-107]() |

Sources:
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:75-152]()

---

## Order Lifecycle and Status

### Order Status State Machine

Orders transition through states defined by `OrderStatus`. The `BrokerageTransactionHandler` updates these states based on incoming `OrderEvent` notifications.

```mermaid
stateDiagram-v2
    [*] --> New : SubmitOrderRequest
    New --> Submitted : Brokerage.PlaceOrder()
    Submitted --> PartiallyFilled : Partial Fill Event
    Submitted --> Filled : Full Fill Event
    Submitted --> Canceled : CancelOrderRequest
    Submitted --> Invalid : Rejected by Broker/Exchange
    PartiallyFilled --> Filled : Remaining Filled
    PartiallyFilled --> CancelPending : Cancel Requested
    CancelPending --> Canceled : Cancellation Confirmed
```

Sources:
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:792-927]()

### Order Requests

Requests are modeled as derived classes of `OrderRequest`:
1. **SubmitOrderRequest**: Instantiates and queues a new order.
2. **UpdateOrderRequest**: Modifies quantity, price, or stop price of an open order.
3. **CancelOrderRequest**: Initiates cancellation of an active order.

Sources:
- [Common/Orders/OrderTicket.cs:167-210]()

---

## Brokerage Integration and Events

The `IBrokerage` interface abstracts communication with trading venues. The `BrokerageTransactionHandler` hooks into brokerage events to process updates asynchronously [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:168-175]():

```csharp
_brokerage.OrdersStatusChanged += OnOrderStatusChanged;
_brokerage.OrderIdChanged += OnBrokerageOrderIdChanged;
_brokerage.OrderUpdated += OnBrokerageOrderUpdated;
```

### Backtesting Simulation

In backtesting mode, `BacktestingBrokerage` acts as the `IBrokerage` implementation, simulating fills against historical market data via configured fill models [Brokerages/Backtesting/BacktestingBrokerage.cs:137-141]().

Sources:
- [Brokerages/Brokerage.cs:39-145]()
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:168-175]()

---

## Order Tickets and OrderEvents

### OrderTicket

An `OrderTicket` (`OrderTicket`) provides a thread-safe synchronization handle allowing algorithms to monitor order progress, retrieve average fill prices, check remaining quantities, or issue cancel/update commands [Common/Orders/OrderTicket.cs:29-170]().

### OrderEvent

An `OrderEvent` represents an execution or status update notification. Key properties include `Status`, `FillPrice`, `FillQuantity`, `OrderFee`, and `Message`, which update the security portfolio and trigger algorithm event handlers (`OnOrderEvent`) [Common/Orders/OrderEvent.cs:30-113]().

Sources:
- [Common/Orders/OrderTicket.cs:29-170]()
- [Common/Orders/OrderEvent.cs:30-113]()

---

# Page: Fee, Fill and Slippage Models

# Fee, Fill and Slippage Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/BasicSetAccountCurrencyWithAmountAlgorithm.cs](Algorithm.CSharp/BasicSetAccountCurrencyWithAmountAlgorithm.cs)
- [Algorithm.CSharp/ExtendedMarketTradingRegressionAlgorithm.cs](Algorithm.CSharp/ExtendedMarketTradingRegressionAlgorithm.cs)
- [Algorithm.CSharp/LimitFillRegressionAlgorithm.cs](Algorithm.CSharp/LimitFillRegressionAlgorithm.cs)
- [Algorithm.CSharp/MarketImpactSlippageModelRegressionAlgorithm.cs](Algorithm.CSharp/MarketImpactSlippageModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/MarketOnOpenOrderSlippageRegressionAlgorithm.cs](Algorithm.CSharp/MarketOnOpenOrderSlippageRegressionAlgorithm.cs)
- [Algorithm.CSharp/OrderTicketDemoAlgorithm.cs](Algorithm.CSharp/OrderTicketDemoAlgorithm.cs)
- [Algorithm.CSharp/ScaledFillForwardDataRegressionAlgorithm.cs](Algorithm.CSharp/ScaledFillForwardDataRegressionAlgorithm.cs)
- [Algorithm.CSharp/SplitEquityRegressionAlgorithm.cs](Algorithm.CSharp/SplitEquityRegressionAlgorithm.cs)
- [Algorithm.CSharp/StopLimitOrderRegressionAlgorithm.cs](Algorithm.CSharp/StopLimitOrderRegressionAlgorithm.cs)
- [Algorithm.CSharp/TimeInForceAlgorithm.cs](Algorithm.CSharp/TimeInForceAlgorithm.cs)
- [Algorithm.CSharp/TrainingInitializeRegressionAlgorithm.cs](Algorithm.CSharp/TrainingInitializeRegressionAlgorithm.cs)
- [Algorithm.CSharp/UniverseOnlyRegressionAlgorithm.cs](Algorithm.CSharp/UniverseOnlyRegressionAlgorithm.cs)
- [Algorithm.CSharp/UniverseSelectionDefinitionsAlgorithm.cs](Algorithm.CSharp/UniverseSelectionDefinitionsAlgorithm.cs)
- [Algorithm.CSharp/UpdateOrderLiveTestAlgorithm.cs](Algorithm.CSharp/UpdateOrderLiveTestAlgorithm.cs)
- [Algorithm.CSharp/UpdateOrderRegressionAlgorithm.cs](Algorithm.CSharp/UpdateOrderRegressionAlgorithm.cs)
- [Algorithm.CSharp/VolumeShareSlippageModelAlgorithm.cs](Algorithm.CSharp/VolumeShareSlippageModelAlgorithm.cs)
- [Algorithm.Python/BasicSetAccountCurrencyAlgorithm.py](Algorithm.Python/BasicSetAccountCurrencyAlgorithm.py)
- [Algorithm.Python/BasicSetAccountCurrencyWithAmountAlgorithm.py](Algorithm.Python/BasicSetAccountCurrencyWithAmountAlgorithm.py)
- [Algorithm.Python/ExtendedMarketTradingRegressionAlgorithm.py](Algorithm.Python/ExtendedMarketTradingRegressionAlgorithm.py)
- [Algorithm.Python/OrderTicketDemoAlgorithm.py](Algorithm.Python/OrderTicketDemoAlgorithm.py)
- [Algorithm.Python/StopLimitOrderRegressionAlgorithm.py](Algorithm.Python/StopLimitOrderRegressionAlgorithm.py)
- [Algorithm.Python/TiingoPriceAlgorithm.py](Algorithm.Python/TiingoPriceAlgorithm.py)
- [Algorithm.Python/TimeInForceAlgorithm.py](Algorithm.Python/TimeInForceAlgorithm.py)
- [Algorithm.Python/TrailingStopOrderRegressionAlgorithm.py](Algorithm.Python/TrailingStopOrderRegressionAlgorithm.py)
- [Algorithm.Python/TrainingExampleAlgorithm.py](Algorithm.Python/TrainingExampleAlgorithm.py)
- [Algorithm.Python/TrainingInitializeRegressionAlgorithm.py](Algorithm.Python/TrainingInitializeRegressionAlgorithm.py)
- [Algorithm.Python/TwoLegCurrencyConversionRegressionAlgorithm.py](Algorithm.Python/TwoLegCurrencyConversionRegressionAlgorithm.py)
- [Algorithm.Python/UniverseOnlyRegressionAlgorithm.py](Algorithm.Python/UniverseOnlyRegressionAlgorithm.py)
- [Algorithm.Python/UniverseSelectedRegressionAlgorithm.py](Algorithm.Python/UniverseSelectedRegressionAlgorithm.py)
- [Algorithm.Python/UniverseUnchangedRegressionAlgorithm.py](Algorithm.Python/UniverseUnchangedRegressionAlgorithm.py)
- [Algorithm.Python/VolumeRenkoConsolidatorAlgorithm.py](Algorithm.Python/VolumeRenkoConsolidatorAlgorithm.py)
- [Algorithm.Python/VolumeShareSlippageModelAlgorithm.py](Algorithm.Python/VolumeShareSlippageModelAlgorithm.py)
- [Algorithm/UniverseDefinitions.cs](Algorithm/UniverseDefinitions.cs)
- [Brokerages/Backtesting/BacktestingBrokerage.cs](Brokerages/Backtesting/BacktestingBrokerage.cs)
- [Common/Brokerages/AlphaStreamsBrokerageModel.cs](Common/Brokerages/AlphaStreamsBrokerageModel.cs)
- [Common/Interfaces/IRegressionAlgorithmDefinition.cs](Common/Interfaces/IRegressionAlgorithmDefinition.cs)
- [Common/Market.cs](Common/Market.cs)
- [Common/Messages/Messages.Orders.Fills.cs](Common/Messages/Messages.Orders.Fills.cs)
- [Common/Orders/Fees/AlphaStreamsFeeModel.cs](Common/Orders/Fees/AlphaStreamsFeeModel.cs)
- [Common/Orders/Fees/InteractiveBrokersFeeModel.cs](Common/Orders/Fees/InteractiveBrokersFeeModel.cs)
- [Common/Orders/Fills/EquityFillModel.cs](Common/Orders/Fills/EquityFillModel.cs)
- [Common/Orders/Fills/Fill.cs](Common/Orders/Fills/Fill.cs)
- [Common/Orders/Fills/FillModel.cs](Common/Orders/Fills/FillModel.cs)
- [Common/Orders/Fills/FillModelParameters.cs](Common/Orders/Fills/FillModelParameters.cs)
- [Common/Orders/Fills/IFillModel.cs](Common/Orders/Fills/IFillModel.cs)
- [Common/Orders/Fills/ImmediateFillModel.cs](Common/Orders/Fills/ImmediateFillModel.cs)
- [Common/Orders/Fills/LatestPriceFillModel.cs](Common/Orders/Fills/LatestPriceFillModel.cs)
- [Common/Orders/OrderEvent.cs](Common/Orders/OrderEvent.cs)
- [Common/Orders/OrderJsonConverter.cs](Common/Orders/OrderJsonConverter.cs)
- [Common/Orders/OrderUpdateEvent.cs](Common/Orders/OrderUpdateEvent.cs)
- [Common/Orders/ReadOrdersResponseJsonConverter.cs](Common/Orders/ReadOrdersResponseJsonConverter.cs)
- [Common/Orders/Serialization/SerializedOrderEvent.cs](Common/Orders/Serialization/SerializedOrderEvent.cs)
- [Common/Orders/Slippage/AlphaStreamsSlippageModel.cs](Common/Orders/Slippage/AlphaStreamsSlippageModel.cs)
- [Common/Orders/Slippage/ConstantSlippageModel.cs](Common/Orders/Slippage/ConstantSlippageModel.cs)
- [Common/Orders/Slippage/MarketImpactSlippageModel.cs](Common/Orders/Slippage/MarketImpactSlippageModel.cs)
- [Common/Orders/Slippage/VolumeShareSlippageModel.cs](Common/Orders/Slippage/VolumeShareSlippageModel.cs)
- [Common/Orders/Slippage/VolumeShareSlippageModel.py](Common/Orders/Slippage/VolumeShareSlippageModel.py)
- [Common/Securities/Future/Futures.cs](Common/Securities/Future/Futures.cs)
- [Common/Securities/Future/FuturesExpiryFunctions.cs](Common/Securities/Future/FuturesExpiryFunctions.cs)
- [Common/Securities/Future/FuturesExpiryUtilityFunctions.cs](Common/Securities/Future/FuturesExpiryUtilityFunctions.cs)
- [Common/Securities/Volatility/BaseVolatilityModel.cs](Common/Securities/Volatility/BaseVolatilityModel.cs)
- [Common/Securities/Volatility/IVolatilityModel.cs](Common/Securities/Volatility/IVolatilityModel.cs)
- [Common/Securities/Volatility/RelativeStandardDeviationVolatilityModel.cs](Common/Securities/Volatility/RelativeStandardDeviationVolatilityModel.cs)
- [Common/Securities/Volatility/StandardDeviationOfReturnsVolatilityModel.cs](Common/Securities/Volatility/StandardDeviationOfReturnsVolatilityModel.cs)
- [Common/Util/CircularQueue.cs](Common/Util/CircularQueue.cs)
- [Data/market-hours/market-hours-database.json](Data/market-hours/market-hours-database.json)
- [Data/symbol-properties/symbol-properties-database.csv](Data/symbol-properties/symbol-properties-database.csv)
- [Tests/Algorithm/UniverseDefinitionsTests.cs](Tests/Algorithm/UniverseDefinitionsTests.cs)
- [Tests/Common/Orders/Fees/AlphaStreamsFeeModelTests.cs](Tests/Common/Orders/Fees/AlphaStreamsFeeModelTests.cs)
- [Tests/Common/Orders/Fees/InteractiveBrokersFeeModelTests.cs](Tests/Common/Orders/Fees/InteractiveBrokersFeeModelTests.cs)
- [Tests/Common/Orders/Fills/BackwardsCompatibilityFillModelsTests.cs](Tests/Common/Orders/Fills/BackwardsCompatibilityFillModelsTests.cs)
- [Tests/Common/Orders/Fills/EquityFillModelTests.LimitFill.cs](Tests/Common/Orders/Fills/EquityFillModelTests.LimitFill.cs)
- [Tests/Common/Orders/Fills/EquityFillModelTests.cs](Tests/Common/Orders/Fills/EquityFillModelTests.cs)
- [Tests/Common/Orders/Fills/ImmediateFillModelTests.cs](Tests/Common/Orders/Fills/ImmediateFillModelTests.cs)
- [Tests/Common/Orders/Fills/LatestPriceFillModelTests.cs](Tests/Common/Orders/Fills/LatestPriceFillModelTests.cs)
- [Tests/Common/Orders/OrderEventTests.cs](Tests/Common/Orders/OrderEventTests.cs)
- [Tests/Common/Orders/OrderJsonConverterTests.cs](Tests/Common/Orders/OrderJsonConverterTests.cs)
- [Tests/Common/Orders/Slippage/MarketImpactSlippageModelTest.cs](Tests/Common/Orders/Slippage/MarketImpactSlippageModelTest.cs)
- [Tests/Common/Orders/Slippage/SlippageModelsTests.cs](Tests/Common/Orders/Slippage/SlippageModelsTests.cs)
- [Tests/Common/Securities/Futures/FuturesExpiryFunctionsTests.cs](Tests/Common/Securities/Futures/FuturesExpiryFunctionsTests.cs)
- [Tests/Common/Securities/Futures/FuturesExpiryUtilityFunctionsTests.cs](Tests/Common/Securities/Futures/FuturesExpiryUtilityFunctionsTests.cs)
- [Tests/Common/Securities/ProcessVolatilityHistoryRequirementsTests.cs](Tests/Common/Securities/ProcessVolatilityHistoryRequirementsTests.cs)
- [Tests/Common/Securities/RelativeStandardDeviationVolatilityModelTests.cs](Tests/Common/Securities/RelativeStandardDeviationVolatilityModelTests.cs)
- [Tests/Common/Securities/StandardDeviationOfReturnsVolatilityModelTests.cs](Tests/Common/Securities/StandardDeviationOfReturnsVolatilityModelTests.cs)
- [Tests/TestData/FuturesExpiryFunctionsTestData.xml](Tests/TestData/FuturesExpiryFunctionsTestData.xml)
- [ToolBox/AlgoSeekFuturesConverter/AlgoSeek.US.Futures.PriceMultipliers.1.1.csv](ToolBox/AlgoSeekFuturesConverter/AlgoSeek.US.Futures.PriceMultipliers.1.1.csv)

</details>



This document describes the fee, fill, and slippage model architecture in LEAN, which simulates brokerage fees, execution behavior, and market impact. These models determine transaction costs and order fill prices during backtesting and provide cost estimation in live trading.

---

## Architecture Overview

Fee, fill, and slippage models are pluggable components attached to each `Security` instance. They are invoked during order processing to calculate transaction costs, account for price slippage, and simulate order fills.

### System Integration

```mermaid
graph TB
    Security["Security<br/>(per symbol)"]
    FeeModel["IFeeModel<br/>GetOrderFee()"]
    FillModel["IFillModel<br/>Fill(), MarketFill(), LimitFill()"]
    SlippageModel["ISlippageModel<br/>GetSlippageApproximation()"]
    BrokerageModel["IBrokerageModel<br/>GetFeeModel(), GetFillModel(), GetSlippageModel()"]
    
    TransactionHandler["BrokerageTransactionHandler"]
    Brokerage["IBrokerage<br/>(BacktestingBrokerage, LiveBrokerage)"]
    Order["Order"]
    OrderEvent["OrderEvent<br/>OrderFee, FillPrice, FillQuantity"]
    
    BrokerageModel -->|"provides default"| FeeModel
    BrokerageModel -->|"provides default"| FillModel
    BrokerageModel -->|"provides default"| SlippageModel
    Security -->|"has"| FeeModel
    Security -->|"has"| FillModel
    Security -->|"has"| SlippageModel
    
    TransactionHandler -->|"processes"| Order
    TransactionHandler -->|"via"| Brokerage
    Brokerage -->|"uses"| FillModel
    FillModel -->|"uses"| SlippageModel
    Brokerage -->|"generates"| OrderEvent
    OrderEvent -->|"calculated by"| FeeModel
    FillModel -->|"accesses"| Security
```

Sources: [Common/Orders/Fills/IFillModel.cs:18-32](), [Common/Orders/OrderEvent.cs:30-75](), [Common/Securities/BuyingPowerModel.cs:151-160]()

---

## Fee Models

Fee models implement the `IFeeModel` interface to calculate transaction costs. Each security has its own fee model, typically initialized by the brokerage model selected in the algorithm.

### IFeeModel Interface

The core interface defines the method for fee calculation:

```csharp
public interface IFeeModel
{
    OrderFee GetOrderFee(OrderFeeParameters parameters);
}
```

The `OrderFeeParameters` contains the security, order, and context. The returned `OrderFee` includes the fee amount and currency.

Sources: [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:25-45]()

### Fee Model Hierarchy

```mermaid
graph TB
    IFeeModel["«interface»<br/>IFeeModel"]
    
    InteractiveBrokersFeeModel["InteractiveBrokersFeeModel<br/>(Tiered/Fixed)"]
    AlphaStreamsFeeModel["AlphaStreamsFeeModel"]
    
    IFeeModel -->|"implemented by"| InteractiveBrokersFeeModel
    IFeeModel -->|"implemented by"| AlphaStreamsFeeModel
    
    InteractiveBrokersFeeModel -->|"Equity"| IBEquity["$0.005/share<br/>Min $1.00"]
    InteractiveBrokersFeeModel -->|"Forex"| IBForex["0.20 bps<br/>Min $2.00"]
    InteractiveBrokersFeeModel -->|"Options"| IBOption["Per contract schedule"]
```

Sources: [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:26-68]()

### InteractiveBrokersFeeModel Implementation

The `InteractiveBrokersFeeModel` implements tier pricing logic for different security types [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:26-68]. It handles complex calculations including minimums, maximums as a percentage of trade value, and currency conversion.

| Security Type | Default Fee Logic |
|---------------|-------------------|
| **Equity** | Variable per-share schedules or tiered configurations. |
| **Options** | Contract-based premium schedules (`_optionFee`) [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:32-34]. |
| **Futures** | Exchange-specific schedules for USA, HKFE, EUREX, and KRX (`_futureFee`) [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:40-48]. |
| **Forex** | Commission rate multiplied by order value with minimum order fee limits [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:101-108]. |

Sources: [Common/Orders/Fees/InteractiveBrokersFeeModel.cs:26-144]()

---

## Fill Models

Fill models implement the `IFillModel` interface and simulate how orders are filled during backtesting. They determine fill prices and quantities based on available market data.

### IFillModel Interface

The interface provides a primary entry point `Fill()` and specific methods for order types [Common/Orders/Fills/FillModel.cs:59-127].

```csharp
public interface IFillModel
{
    Fill Fill(FillModelParameters parameters);
}
```

The `FillModel.Fill` implementation switches on `OrderType` to route requests to specialized handlers such as `MarketFill`, `LimitFill`, `StopMarketFill`, or `ComboMarketFill` [Common/Orders/Fills/FillModel.cs:66-125].

Sources: [Common/Orders/Fills/FillModel.cs:32-127]()

### Fill Model Hierarchy

```mermaid
graph TB
    IFillModel["«interface»<br/>IFillModel"]
    
    FillModel["FillModel<br/>(Base Class)"]
    ImmediateFillModel["ImmediateFillModel<br/>(Fills at latest price)"]
    EquityFillModel["EquityFillModel<br/>(Volume/Spread aware)"]
    LatestPriceFillModel["LatestPriceFillModel"]
    
    IFillModel -->|"implemented by"| FillModel
    FillModel -->|"extended by"| ImmediateFillModel
    FillModel -->|"extended by"| EquityFillModel
    FillModel -->|"extended by"| LatestPriceFillModel
    
    ImmediateFillModel -->|"Behavior"| ImmBeh["Fills immediately using<br/>current Bid/Ask or Last"]
    EquityFillModel -->|"Behavior"| EqBeh["Checks volume limits<br/>and price triggers"]
```

Sources: [Common/Orders/Fills/FillModel.cs:30-50](), [Common/Orders/Fills/ImmediateFillModel.cs:24](), [Common/Orders/Fills/EquityFillModel.cs:28-40]()

---

## Slippage Models

Slippage models implement the `ISlippageModel` interface to estimate adverse price movement against an order execution based on market conditions, volume, or constant percentages.

### ISlippageModel Interface

```csharp
public interface ISlippageModel
{
    decimal GetSlippageApproximation(Security security, Order order);
}
```

### Slippage Model Hierarchy

```mermaid
graph TB
    ISlippageModel["«interface»<br/>ISlippageModel"]
    
    ConstantSlippageModel["ConstantSlippageModel<br/>(Fixed %)"]
    VolumeShareSlippageModel["VolumeShareSlippageModel<br/>(Volume impact)"]
    MarketImpactSlippageModel["MarketImpactSlippageModel"]
    AlphaStreamsSlippageModel["AlphaStreamsSlippageModel"]
    
    ISlippageModel -->|"implemented by"| ConstantSlippageModel
    ISlippageModel -->|"implemented by"| VolumeShareSlippageModel
    ISlippageModel -->|"implemented by"| MarketImpactSlippageModel
    ISlippageModel -->|"implemented by"| AlphaStreamsSlippageModel
```

Sources: [Common/Orders/Slippage/ConstantSlippageModel.cs](), [Common/Orders/Slippage/VolumeShareSlippageModel.cs](), [Common/Orders/Slippage/MarketImpactSlippageModel.cs]()

---

## Order Fill Simulation in Backtesting

In backtesting, order fills are simulated by the `BacktestingBrokerage` [Brokerages/Backtesting/BacktestingBrokerage.cs:34-38]. The brokerage maintains pending orders and scans them against incoming market data updates to invoke the security's fill model.

### Fill Simulation Flow

```mermaid
sequenceDiagram
    participant Engine as "AlgorithmManager"
    participant Brokerage as "BacktestingBrokerage"
    participant FillModel as "IFillModel"
    participant Security as "Security"
    
    Engine->>Brokerage: Scan()
    Brokerage->>Brokerage: Get Pending Orders
    loop For Each Order
        Brokerage->>FillModel: Fill(FillModelParameters)
        FillModel->>Security: Get Current Price/Data
        Security-->>FillModel: TradeBar / QuoteBar
        FillModel-->>Brokerage: Fill (OrderEvents)
    end
    Brokerage->>Engine: Update Portfolio with Fills
```

Sources: [Brokerages/Backtesting/BacktestingBrokerage.cs:34-80](), [Common/Orders/Fills/FillModel.cs:57-127]()

---

Sources: [Brokerages/Backtesting/BacktestingBrokerage.cs](), [Common/Orders/Fills/FillModel.cs](), [Common/Orders/Fees/InteractiveBrokersFeeModel.cs](), [Common/Orders/OrderEvent.cs]()

---

# Page: Portfolio Management

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/TrainingExampleAlgorithm.cs](Algorithm.CSharp/TrainingExampleAlgorithm.cs)
- [Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs](Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs)
- [Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs](Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs)
- [Common/Currencies.cs](Common/Currencies.cs)
- [Common/Data/SubscriptionDataConfig.cs](Common/Data/SubscriptionDataConfig.cs)
- [Common/Data/SubscriptionManager.cs](Common/Data/SubscriptionManager.cs)
- [Common/Interfaces/IAlgorithmSubscriptionManager.cs](Common/Interfaces/IAlgorithmSubscriptionManager.cs)
- [Common/Securities/Cash.cs](Common/Securities/Cash.cs)
- [Common/Securities/CashBook.cs](Common/Securities/CashBook.cs)
- [Common/Securities/SecurityManager.cs](Common/Securities/SecurityManager.cs)
- [Common/Securities/SecurityPortfolioManager.cs](Common/Securities/SecurityPortfolioManager.cs)
- [Engine/DataFeeds/DataManager.cs](Engine/DataFeeds/DataManager.cs)
- [Tests/Common/CurrenciesTests.cs](Tests/Common/CurrenciesTests.cs)
- [Tests/Common/Data/SubscriptionManagerTests.cs](Tests/Common/Data/SubscriptionManagerTests.cs)
- [Tests/Common/Securities/CashBookTests.cs](Tests/Common/Securities/CashBookTests.cs)
- [Tests/Common/Securities/CashTests.cs](Tests/Common/Securities/CashTests.cs)
- [Tests/Common/Securities/SecurityManagerTests.cs](Tests/Common/Securities/SecurityManagerTests.cs)
- [Tests/Common/Securities/SecurityPortfolioManagerTests.cs](Tests/Common/Securities/SecurityPortfolioManagerTests.cs)

</details>



The LEAN portfolio management system tracks security holdings, cash balances, and portfolio values across multiple currencies and asset types. The system is accessible through three main properties on the `QCAlgorithm` class: `Portfolio`, `Securities`, and `Transactions`. These components work together to maintain an accurate view of the algorithm's financial state during both backtesting and live trading.

**Child Pages:**
- See [Security Management](#6.1) for details on `SecurityManager`, `Security` classes, and security types.
- See [Portfolio and Cash Management](#6.2) for `SecurityPortfolioManager`, holdings, cash book operations, and margin calculations.
- See [Buying Power and Margin Models](#6.3) for `IBuyingPowerModel`, margin models, and margin calls.
- See [Options Modelling and Strategies](#6.4) for option pricing models, Greeks, and strategies.

## Architecture Overview

The portfolio management system is built around three main components accessible from `QCAlgorithm`:

| Property | Type | Purpose |
|----------|------|---------|
| `Portfolio` | `SecurityPortfolioManager` | Tracks holdings, cash, portfolio value, and margin. |
| `Securities` | `SecurityManager` | Collection of tradeable securities (equities, options, futures, etc.). |
| `Transactions` | `SecurityTransactionManager` | Manages order submission, fills, and order state. |

### Component Interaction Diagram
The following diagram illustrates how the core management entities relate to their underlying data structures.

```mermaid
graph TB
    subgraph "QCAlgorithm_Entity_Space"
        Portfolio["SecurityPortfolioManager"]
        Securities["SecurityManager"]
        Transactions["SecurityTransactionManager"]
    end
    
    subgraph "Portfolio_Components"
        CashBook["CashBook"]
        Holdings["SecurityHolding"]
        Positions["SecurityPositionGroupModel"]
    end
    
    subgraph "Securities_Components"
        Security["Security"]
        DataSubs["SubscriptionDataConfig"]
    end
    
    Portfolio -->|"contains"| CashBook
    Portfolio -->|"indexes"| Holdings
    Portfolio -->|"manages"| Positions
    Portfolio -->|"references"| Securities
    Portfolio -->|"references"| Transactions
    
    Securities -->|"contains"| Security
    Security -->|"defines"| DataSubs
```
Sources: [Common/Securities/SecurityPortfolioManager.cs:35-72](), [Common/Securities/SecurityManager.cs:30-46]()

## Initialization and Data Integration

Portfolio initialization ensures that the engine has the necessary capital and data feeds to value assets. A critical part of this is the `CashBook`, which manages multi-currency balances and ensures that the `SubscriptionManager` provides the necessary currency conversion data.

### Data Feed Synchronization
The system automatically ensures that conversion rates are updated by creating internal data subscriptions for currency pairs that are not explicitly traded by the user.

```mermaid
sequenceDiagram
    participant CB as "CashBook"
    participant C as "Cash"
    participant SM as "SubscriptionManager"
    participant DM as "DataManager"
    participant SEC as "SecurityManager"

    Note over CB,SEC: "EnsureCurrencyDataFeeds Workflow"
    CB->>C: "EnsureCurrencyDataFeed()"
    C->>SM: "Add()"
    SM->>DM: "SubscriptionDataConfigService.Add()"
    DM->>SEC: "Add(internalSecurity)"
    Note right of SEC: "Security is marked IsInternalFeed = true"
    SEC->>C: "SetLocalTimeKeeper()"
    C->>C: "Update ConversionRate"
```
Sources: [Common/Securities/CashBook.cs:117-146](), [Common/Securities/Cash.cs:165-184](), [Common/Data/SubscriptionManager.cs:42-51]()

## Runtime Update Flow

During algorithm execution, the portfolio is updated through two main pathways: order fills and market data updates.

1.  **Order Fills**: When an `OrderEvent` is generated, portfolio update methods process the fill, updating the `SecurityHolding` and adjusting `Cash` balances in the `CashBook`.
2.  **Price Updates**: As new data arrives, prices are updated, invalidating the cached total portfolio value and forcing a recalculation across all holdings and cash values in the account currency.

### Portfolio State Update Sequence

```mermaid
sequenceDiagram
    participant AM as "AlgorithmManager"
    participant SEC as "Security"
    participant HOLD as "SecurityHolding"
    participant PORT as "SecurityPortfolioManager"
    participant CB as "CashBook"

    rect rgb(240, 240, 240)
    Note over AM,CB: "Market Data Update"
    AM->>SEC: "SetMarketPrice(data)"
    SEC->>HOLD: "Update price properties"
    HOLD->>PORT: "InvalidateTotalPortfolioValue()"
    end

    rect rgb(240, 240, 240)
    Note over AM,CB: "Transaction Fill Update"
    AM->>PORT: "ProcessFills(OrderEvents)"
    PORT->>HOLD: "ApplyFill(fill)"
    PORT->>CB: "AddAmount(settledCash)"
    PORT->>PORT: "InvalidateTotalPortfolioValue()"
    end
```
Sources: [Common/Securities/SecurityPortfolioManager.cs:120-124](), [Common/Securities/Cash.cs:176-184]()

## Position and Margin Management

The portfolio system tracks positions and margin requirements through the `SecurityPositionGroupModel`, which groups related positions for more accurate margin calculations.

For details on security management classes, see [Security Management](#6.1).
For details on holdings, cash book calculations, and trade statistics, see [Portfolio and Cash Management](#6.2).
For details on buying power models, margin requirements, and margin calls, see [Buying Power and Margin Models](#6.3).
For details on option pricing models, Greeks, and strategies, see [Options Modelling and Strategies](#6.4).

Sources: [Common/Securities/SecurityPortfolioManager.cs:45-72]()

---

# Page: Security Management

# Security Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/CustomSecurityInitializerAlgorithm.cs](Algorithm.CSharp/CustomSecurityInitializerAlgorithm.cs)
- [Algorithm.CSharp/FutureDataMappingModeFallbackRegressionAlgorithm.cs](Algorithm.CSharp/FutureDataMappingModeFallbackRegressionAlgorithm.cs)
- [Algorithm.CSharp/FutureUniverseOpenInterestRegressionAlgorithm.cs](Algorithm.CSharp/FutureUniverseOpenInterestRegressionAlgorithm.cs)
- [Algorithm.CSharp/IndexOptionUniverseOpenInterestRegressionAlgorithm.cs](Algorithm.CSharp/IndexOptionUniverseOpenInterestRegressionAlgorithm.cs)
- [Algorithm.CSharp/ManuallySetMarketHoursAndSymbolPropertiesDatabaseEntriesAlgorithm.cs](Algorithm.CSharp/ManuallySetMarketHoursAndSymbolPropertiesDatabaseEntriesAlgorithm.cs)
- [Algorithm.CSharp/OptionUniverseOpenInterestRegressionAlgorithm.cs](Algorithm.CSharp/OptionUniverseOpenInterestRegressionAlgorithm.cs)
- [Algorithm.CSharp/StableCoinsRegressionAlgorithm.cs](Algorithm.CSharp/StableCoinsRegressionAlgorithm.cs)
- [Algorithm.Python/CustomSecurityInitializerAlgorithm.py](Algorithm.Python/CustomSecurityInitializerAlgorithm.py)
- [Algorithm.Python/FutureDataMappingModeFallbackRegressionAlgorithm.py](Algorithm.Python/FutureDataMappingModeFallbackRegressionAlgorithm.py)
- [Algorithm.Python/ManuallySetMarketHoursAndSymbolPropertiesDatabaseEntriesAlgorithm.py](Algorithm.Python/ManuallySetMarketHoursAndSymbolPropertiesDatabaseEntriesAlgorithm.py)
- [Algorithm.Python/StableCoinsRegressionAlgorithm.py](Algorithm.Python/StableCoinsRegressionAlgorithm.py)
- [Common/Data/UniverseSelection/DerivativeUniverseData.cs](Common/Data/UniverseSelection/DerivativeUniverseData.cs)
- [Common/Securities/BrokerageModelSecurityInitializer.cs](Common/Securities/BrokerageModelSecurityInitializer.cs)
- [Common/Securities/Cfd/Cfd.cs](Common/Securities/Cfd/Cfd.cs)
- [Common/Securities/CompositeSecurityInitializer.cs](Common/Securities/CompositeSecurityInitializer.cs)
- [Common/Securities/ContractSymbolProperties.cs](Common/Securities/ContractSymbolProperties.cs)
- [Common/Securities/Crypto/Crypto.cs](Common/Securities/Crypto/Crypto.cs)
- [Common/Securities/CryptoFuture/CryptoFuture.cs](Common/Securities/CryptoFuture/CryptoFuture.cs)
- [Common/Securities/Equity/Equity.cs](Common/Securities/Equity/Equity.cs)
- [Common/Securities/Forex/Forex.cs](Common/Securities/Forex/Forex.cs)
- [Common/Securities/FuncSecurityInitializer.cs](Common/Securities/FuncSecurityInitializer.cs)
- [Common/Securities/FuncSecuritySeeder.cs](Common/Securities/FuncSecuritySeeder.cs)
- [Common/Securities/Future/Future.cs](Common/Securities/Future/Future.cs)
- [Common/Securities/Future/FutureCache.cs](Common/Securities/Future/FutureCache.cs)
- [Common/Securities/FutureOption/FutureOption.cs](Common/Securities/FutureOption/FutureOption.cs)
- [Common/Securities/FutureOption/FutureOptionCache.cs](Common/Securities/FutureOption/FutureOptionCache.cs)
- [Common/Securities/ISecurityInitializer.cs](Common/Securities/ISecurityInitializer.cs)
- [Common/Securities/ISecuritySeeder.cs](Common/Securities/ISecuritySeeder.cs)
- [Common/Securities/Index/Index.cs](Common/Securities/Index/Index.cs)
- [Common/Securities/IndexOption/IndexOption.cs](Common/Securities/IndexOption/IndexOption.cs)
- [Common/Securities/IndexOption/IndexOptionCache.cs](Common/Securities/IndexOption/IndexOptionCache.cs)
- [Common/Securities/Option/Option.cs](Common/Securities/Option/Option.cs)
- [Common/Securities/Option/OptionCache.cs](Common/Securities/Option/OptionCache.cs)
- [Common/Securities/Option/OptionSymbolProperties.cs](Common/Securities/Option/OptionSymbolProperties.cs)
- [Common/Securities/Security.cs](Common/Securities/Security.cs)
- [Common/Securities/SecurityCache.cs](Common/Securities/SecurityCache.cs)
- [Common/Securities/SecurityCacheProvider.cs](Common/Securities/SecurityCacheProvider.cs)
- [Common/Securities/SecurityService.cs](Common/Securities/SecurityService.cs)
- [Common/Util/CurrencyPairUtil.cs](Common/Util/CurrencyPairUtil.cs)
- [Engine/DataFeeds/SubscriptionCollection.cs](Engine/DataFeeds/SubscriptionCollection.cs)
- [Tests/Algorithm/AlgorithmAddSecurityTests.cs](Tests/Algorithm/AlgorithmAddSecurityTests.cs)
- [Tests/Common/Data/UniverseSelection/DerivativeUniverseDataTests.cs](Tests/Common/Data/UniverseSelection/DerivativeUniverseDataTests.cs)
- [Tests/Common/Orders/OrderTests.cs](Tests/Common/Orders/OrderTests.cs)
- [Tests/Common/Securities/BrokerageModelSecurityInitializerTests.cs](Tests/Common/Securities/BrokerageModelSecurityInitializerTests.cs)
- [Tests/Common/Securities/Cfd/CfdTests.cs](Tests/Common/Securities/Cfd/CfdTests.cs)
- [Tests/Common/Securities/SecurityCacheTests.cs](Tests/Common/Securities/SecurityCacheTests.cs)
- [Tests/Common/Securities/SecurityServiceTests.cs](Tests/Common/Securities/SecurityServiceTests.cs)
- [Tests/Common/Securities/SecurityTests.cs](Tests/Common/Securities/SecurityTests.cs)
- [Tests/Common/Util/CurrencyPairUtilTests.cs](Tests/Common/Util/CurrencyPairUtilTests.cs)
- [Tests/Engine/DataFeeds/SubscriptionCollectionTests.cs](Tests/Engine/DataFeeds/SubscriptionCollectionTests.cs)
- [Tests/ToolBox/RandomDataGenerator/RandomDataGeneratorTests.cs](Tests/ToolBox/RandomDataGenerator/RandomDataGeneratorTests.cs)
- [ToolBox/RandomDataGenerator/InMemoryDataDownloader.cs](ToolBox/RandomDataGenerator/InMemoryDataDownloader.cs)
- [ToolBox/RandomDataGenerator/RandomDataGenerator.cs](ToolBox/RandomDataGenerator/RandomDataGenerator.cs)
- [ToolBox/RandomDataGenerator/RandomDataGeneratorHelper.cs](ToolBox/RandomDataGenerator/RandomDataGeneratorHelper.cs)

</details>



## Purpose and Scope
This document covers the security management system in LEAN, which provides a comprehensive framework for managing tradable instruments throughout their lifecycle. The system consists of components such as `SecurityManager` for security collection management, `SecurityService` for instantiating securities, `SecurityCache` for price and data buffering, and asset-class subclasses (`Equity`, `Option`, `Future`, `Forex`, `Crypto`, `Index`, `CFD`). Additionally, it details security initializers and seeders (`BrokerageModelSecurityInitializer`) that configure behavioral models during initialization.

---

## SecurityManager
The `SecurityManager` class serves as the central repository for all securities in an algorithm. It implements `IDictionary<Symbol, Security>` to provide indexed access to securities by their symbols and maintains the complete collection of tradable instruments.

**Diagram: SecurityManager Architecture**
```mermaid
graph TB
    subgraph "Algorithm Space"
        QCAlgorithm["QCAlgorithm"]
    end

    subgraph "Security Management Space"
        Securities["Securities<br/>(SecurityManager)"]
        Collection["Security Collection<br/>Dictionary&lt;Symbol, Security&gt;"]
    end
    
    QCAlgorithm --> Securities
    Securities --> Collection
    
    subgraph "Security Factory Logic"
        CreateSecurity["CreateSecurity()"]
        Equity["Equity.cs"]
        Forex["Forex.cs"]
        Option["Option.cs"]
        Future["Future.cs"]
        Crypto["Crypto.cs"]
    end
    
    Securities -- "Instantiates" --> CreateSecurity
    CreateSecurity --> Equity
    CreateSecurity --> Forex
    CreateSecurity --> Option
    CreateSecurity --> Future
    CreateSecurity --> Crypto
    
    Collection --> SPY["Securities['SPY']"]
    Collection --> EURUSD["Securities['EURUSD']"]
```
Sources: `[Common/Securities/SecurityManager.cs:30-45]`, `[Common/Securities/Security.cs:47-48]`

### Security Lifecycle Management
Securities are added to the `SecurityManager` during algorithm initialization or dynamically through universe selection. The algorithm accesses securities through the `Securities` property. The `SecurityManager` coordinates with the `LocalTimeKeeper` `[Common/Securities/Security.cs:50]()` to ensure all securities maintain a synchronized time state.

Sources: `[Common/Securities/SecurityManager.cs:30-100]`, `[Common/Securities/Security.cs:47-60]`

---

## Security Base Class
The `Security` class `[Common/Securities/Security.cs:47]` serves as the base vehicle properties class and provides a common interface to all assets in QuantConnect. Each security maintains its own state including trade start-stop dates, price, market hours, holdings information, and behavioral models.

**Diagram: Security Component Structure**
```mermaid
graph TB
    subgraph "Security Entity"
        Security["Security.cs"]
        Symbol["Symbol.cs"]
        Holdings["SecurityHolding.cs"]
        Cache["SecurityCache.cs"]
    end

    Security --> Symbol
    Security --> Holdings
    Security --> Cache

    subgraph "Behavioral Models (Interfaces)"
        IFeeModel["IFeeModel"]
        IFillModel["IFillModel"]
        ISlippageModel["ISlippageModel"]
        IBuyingPowerModel["IBuyingPowerModel"]
        ISettlementModel["ISettlementModel"]
    end

    Security --> IFeeModel
    Security --> IFillModel
    Security --> ISlippageModel
    Security --> IBuyingPowerModel
    Security --> ISettlementModel
```
Sources: `[Common/Securities/Security.cs:47-210]`, `[Common/Securities/SecurityHolding.cs:24]`

### Security Properties
Each `Security` instance provides access to current market data and position information via its `Cache` `[Common/Securities/SecurityCache.cs:33]` and `Holdings` objects.

| Property | Type | Description |
|----------|------|-------------|
| `Symbol` | `Symbol` | Unique asset identifier `[Common/Securities/Security.cs:93]` |
| `Holdings` | `SecurityHolding` | Current position and PnL metrics |
| `Exchange` | `SecurityExchange` | Market hours and trading calendar `[Common/Securities/Security.cs:202]` |
| `Cache` | `SecurityCache` | Latest price data storage and temporary properties `[Common/Securities/Security.cs:183]` |
| `Price` | `decimal` | Current price from cache `[Common/Securities/Security.cs:230]` |
| `QuoteCurrency` | `Cash` | Currency object used for converting the quote currency `[Common/Securities/Security.cs:98]` |

Sources: `[Common/Securities/Security.cs:47-230]`

---

## Asset-Class Subclasses
LEAN implements specialized subclasses extending the base `Security` class for each supported asset class.

### Equity
The `Equity` class `[Common/Securities/Equity/Equity.cs:28]` handles stock-specific behavior. It exposes a `Shortable` property and `TotalShortableQuantity` via its `ShortableProvider` `[Common/Securities/Equity/Equity.cs:50,62]`.
- **Default Leverage:** 2:1 `[Common/Securities/Equity/Equity.cs:91]`
- **Settlement:** Default 1 day `[Common/Securities/Equity/Equity.cs:33]`
- **Models:** Uses `EquityFillModel` `[Common/Securities/Equity/Equity.cs:86]` and `InteractiveBrokersFeeModel` `[Common/Securities/Equity/Equity.cs:87]`.

Sources: `[Common/Securities/Equity/Equity.cs:28-101]`

### Option
The `Option` class `[Common/Securities/Option/Option.cs:38]` implements `IDerivativeSecurity` and `IOptionPrice`. It manages option-specific configurations, underlying securities, pricing models, and exercise mechanisms.
- **Models:** Uses `OptionMarginModel` `[Common/Securities/Option/Option.cs:80]` and `OptionPortfolioModel` `[Common/Securities/Option/Option.cs:74]`.
- **Pricing:** Integrates `IOptionPriceModelProvider` `[Common/Securities/Option/Option.cs:68]` for option Greeks and implied volatility calculations.

Sources: `[Common/Securities/Option/Option.cs:38-133]`

### Future
The `Future` class `[Common/Securities/Future/Future.cs:31]` implements `IContinuousSecurity` to handle expiration-based contracts and continuous future mapping.
- **Settlement:** Cash settlement by default `[Common/Securities/Future/Future.cs:100]`.
- **Models:** Uses `FutureMarginModel` `[Common/Securities/Future/Future.cs:98]`, `FutureFillModel` `[Common/Securities/Future/Future.cs:85]`, and `FutureSettlementModel` `[Common/Securities/Future/Future.cs:88]`.

Sources: `[Common/Securities/Future/Future.cs:31-100]`

### Forex
The `Forex` class `[Common/Securities/Forex/Forex.cs:29]` represents currency pairs implementing `IBaseCurrencySymbol`. It tracks both a `BaseCurrency` `[Common/Securities/Forex/Forex.cs:38]` and a `QuoteCurrency`.
- **Default Leverage:** 50:1 `[Common/Securities/Forex/Forex.cs:69]`
- **Decomposition:** Provides `DecomposeCurrencyPair` `[Common/Securities/Forex/Forex.cs:130]` to split currency strings like "EURUSD".

Sources: `[Common/Securities/Forex/Forex.cs:29-79]`

### Crypto and CryptoFuture
`Crypto` `[Common/Securities/Crypto/Crypto.cs:30]` handles digital asset pairs, while `CryptoFuture` handles crypto-derivative contracts. `Crypto` utilizes `GDAXFeeModel` `[Common/Securities/Crypto/Crypto.cs:66]` and `CashBuyingPowerModel` `[Common/Securities/Crypto/Crypto.cs:70]`.

Sources: `[Common/Securities/Crypto/Crypto.cs:30-80]`

### Index and CFD
`Index` represents benchmark index values, and `Cfd` `[Common/Securities/Cfd/Cfd.cs:28]` handles contracts for difference with a default constant zero fee model `[Common/Securities/Cfd/Cfd.cs:75]` and 50:1 margin model `[Common/Securities/Cfd/Cfd.cs:79]`.

Sources: `[Common/Securities/Cfd/Cfd.cs:28-89]`

---

## SecurityCache
The `SecurityCache` class `[Common/Securities/SecurityCache.cs:33]` serves as the storage location for recent security data points and temporary properties.
- **Price Priority:** Prioritizes `QuoteBar` data over `TradeBar` data when timestamps are identical `[Common/Securities/SecurityCache.cs:179-180]`.
- **Properties Dictionary:** Manages custom user or internal key-value properties `[Common/Securities/SecurityCache.cs:115]`.
- **Data Access:** Exposes properties like `Price`, `Open`, `High`, `Low`, `Close`, `BidPrice`, `AskPrice`, and `Volume` `[Common/Securities/SecurityCache.cs:60-106]`.

Sources: `[Common/Securities/SecurityCache.cs:33-125]`

---

## SecurityService
The `SecurityService` class `[Common/Securities/SecurityService.cs:31]` implements `ISecurityService` and is responsible for instantiating new `Security` objects. It coordinates across database resources:
- `MarketHoursDatabase` `[Common/Securities/SecurityService.cs:34]`
- `SymbolPropertiesDatabase` `[Common/Securities/SecurityService.cs:35]`
- `CashBook` `[Common/Securities/SecurityService.cs:33]`
- `ISecurityInitializerProvider` `[Common/Securities/SecurityService.cs:37]`

When creating a security, `SecurityService` resolves exchange hours, queries symbol properties, updates the `CashBook` with quote/base currencies, and invokes security initializers.

Sources: `[Common/Securities/SecurityService.cs:31-155]`

---

## Security Initializers and Seeders
Security initializers implement `ISecurityInitializer` to set up trading models after a security is instantiated.

### BrokerageModelSecurityInitializer
The `BrokerageModelSecurityInitializer` class `[Common/Securities/BrokerageModelSecurityInitializer.cs:26]` configures security models according to an `IBrokerageModel`:
- `FillModel` `[Common/Securities/BrokerageModelSecurityInitializer.cs:59]`
- `FeeModel` `[Common/Securities/BrokerageModelSecurityInitializer.cs:60]`
- `SlippageModel` `[Common/Securities/BrokerageModelSecurityInitializer.cs:61]`
- `SettlementModel` `[Common/Securities/BrokerageModelSecurityInitializer.cs:62]`
- `BuyingPowerModel` `[Common/Securities/BrokerageModelSecurityInitializer.cs:63]`
- Leverages and Shortable Providers `[Common/Securities/BrokerageModelSecurityInitializer.cs:66-67]`
- Seeds the initial security price via `ISecuritySeeder` `[Common/Securities/BrokerageModelSecurityInitializer.cs:69]`

Sources: `[Common/Securities/BrokerageModelSecurityInitializer.cs:26-70]`

---

# Page: Portfolio and Cash Management

# Portfolio and Cash Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/CustomVolatilityModelAlgorithm.cs](Algorithm.CSharp/CustomVolatilityModelAlgorithm.cs)
- [Algorithm.CSharp/SplitOnTradeBuilderRegressionAlgorithm.cs](Algorithm.CSharp/SplitOnTradeBuilderRegressionAlgorithm.cs)
- [Algorithm.CSharp/TrainingExampleAlgorithm.cs](Algorithm.CSharp/TrainingExampleAlgorithm.cs)
- [Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs](Algorithm.CSharp/UnsettledCashWhenQuoteCurrencyIsNotAccountCurrencyAlgorithm.cs)
- [Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs](Algorithm.CSharp/WarmupTrainRegressionAlgorithm.cs)
- [Common/Currencies.cs](Common/Currencies.cs)
- [Common/Data/SubscriptionDataConfig.cs](Common/Data/SubscriptionDataConfig.cs)
- [Common/Data/SubscriptionManager.cs](Common/Data/SubscriptionManager.cs)
- [Common/Interfaces/IAlgorithmSubscriptionManager.cs](Common/Interfaces/IAlgorithmSubscriptionManager.cs)
- [Common/Interfaces/ITradeBuilder.cs](Common/Interfaces/ITradeBuilder.cs)
- [Common/Securities/Cash.cs](Common/Securities/Cash.cs)
- [Common/Securities/CashBook.cs](Common/Securities/CashBook.cs)
- [Common/Securities/Cfd/CfdHolding.cs](Common/Securities/Cfd/CfdHolding.cs)
- [Common/Securities/Crypto/CryptoHolding.cs](Common/Securities/Crypto/CryptoHolding.cs)
- [Common/Securities/Equity/EquityHolding.cs](Common/Securities/Equity/EquityHolding.cs)
- [Common/Securities/Forex/ForexHolding.cs](Common/Securities/Forex/ForexHolding.cs)
- [Common/Securities/SecurityHolding.cs](Common/Securities/SecurityHolding.cs)
- [Common/Securities/SecurityManager.cs](Common/Securities/SecurityManager.cs)
- [Common/Securities/SecurityPortfolioManager.cs](Common/Securities/SecurityPortfolioManager.cs)
- [Common/Statistics/AlgorithmPerformance.cs](Common/Statistics/AlgorithmPerformance.cs)
- [Common/Statistics/PerformanceMetrics.cs](Common/Statistics/PerformanceMetrics.cs)
- [Common/Statistics/PortfolioStatistics.cs](Common/Statistics/PortfolioStatistics.cs)
- [Common/Statistics/Statistics.cs](Common/Statistics/Statistics.cs)
- [Common/Statistics/StatisticsBuilder.cs](Common/Statistics/StatisticsBuilder.cs)
- [Common/Statistics/Trade.cs](Common/Statistics/Trade.cs)
- [Common/Statistics/TradeBuilder.cs](Common/Statistics/TradeBuilder.cs)
- [Common/Statistics/TradeStatistics.cs](Common/Statistics/TradeStatistics.cs)
- [Engine/DataFeeds/DataManager.cs](Engine/DataFeeds/DataManager.cs)
- [Tests/Common/CurrenciesTests.cs](Tests/Common/CurrenciesTests.cs)
- [Tests/Common/Data/SubscriptionManagerTests.cs](Tests/Common/Data/SubscriptionManagerTests.cs)
- [Tests/Common/Securities/CashBookTests.cs](Tests/Common/Securities/CashBookTests.cs)
- [Tests/Common/Securities/CashTests.cs](Tests/Common/Securities/CashTests.cs)
- [Tests/Common/Securities/Forex/ForexHoldingTest.cs](Tests/Common/Securities/Forex/ForexHoldingTest.cs)
- [Tests/Common/Securities/SecurityManagerTests.cs](Tests/Common/Securities/SecurityManagerTests.cs)
- [Tests/Common/Securities/SecurityPortfolioManagerTests.cs](Tests/Common/Securities/SecurityPortfolioManagerTests.cs)
- [Tests/Common/Statistics/AnnualPerformanceTests.cs](Tests/Common/Statistics/AnnualPerformanceTests.cs)
- [Tests/Common/Statistics/PortfolioStatisticsTests.cs](Tests/Common/Statistics/PortfolioStatisticsTests.cs)
- [Tests/Common/Statistics/TrackingErrorTests.cs](Tests/Common/Statistics/TrackingErrorTests.cs)
- [Tests/Common/Statistics/TradeBuilderTests.cs](Tests/Common/Statistics/TradeBuilderTests.cs)
- [Tests/Common/Statistics/TradeStatisticsTests.cs](Tests/Common/Statistics/TradeStatisticsTests.cs)

</details>



This page documents the portfolio and cash management system in LEAN, explaining how `SecurityPortfolioManager`, `SecurityHolding`, `CashBook`, currency conversion, portfolio value calculation, and trade statistics are implemented. The system is accessed via the `algorithm.Portfolio` property in user algorithms.

For security-specific holdings tracking, see [Security Management (6.1)](). For transaction processing, see [Transaction Handling (5.2)]().

## Core Components

The portfolio and cash management system in LEAN consists of several interconnected components that track holdings, cash balances, and handle currency conversions.

**Core Portfolio and Cash Management Class Diagram**

```mermaid
classDiagram
    class QCAlgorithm {
        +SecurityPortfolioManager Portfolio
        +SecurityManager Securities
        +SecurityTransactionManager Transactions
    }
    
    class SecurityPortfolioManager {
        +CashBook CashBook
        +CashBook UnsettledCashBook
        +SecurityManager Securities
        +SecurityTransactionManager Transactions
        +SecurityPositionGroupModel Positions
        +IMarginCallModel MarginCallModel
        +decimal TotalPortfolioValue
        +decimal Cash
        +decimal UnsettledCash
        +decimal TotalMarginUsed
        +decimal MarginRemaining
        +decimal TotalUnrealizedProfit
        +ProcessFill(SecurityPortfolioManager, OrderEvent)
        +SetCash(decimal)
        +SetCash(string, decimal, decimal)
        +SetAccountCurrency(string, decimal?)
        +InvalidateTotalPortfolioValue()
    }
    
    class CashBook {
        +string AccountCurrency
        +decimal TotalValueInAccountCurrency
        +Dictionary~string,Cash~ currencies
        +Add(string, decimal, decimal)
        +Convert(decimal, string, string)
        +EnsureCurrencyDataFeeds(SecurityManager, ...)
    }
    
    class Cash {
        +string Symbol
        +decimal Amount
        +decimal ConversionRate
        +ICurrencyConversion CurrencyConversion
        +decimal ValueInAccountCurrency
        +SetAmount(decimal)
        +AddAmount(decimal)
        +Update()
        +EnsureCurrencyDataFeed(Security, ...)
    }
    
    class SecurityManager {
        +Add(Symbol, Security)
        +Remove(Symbol)
        +TryGetValue(Symbol, out Security)
    }
    
    class ICurrencyConversion {
        <<interface>>
        +decimal ConversionRate
        +Update()
    }
    
    QCAlgorithm --> SecurityPortfolioManager
    SecurityPortfolioManager --> CashBook
    SecurityPortfolioManager --> CashBook : UnsettledCashBook
    SecurityPortfolioManager --> SecurityManager
    CashBook --> Cash
    Cash --> ICurrencyConversion
```

Sources:
- [Common/Securities/SecurityPortfolioManager.cs:35-123]()
- [Common/Securities/CashBook.cs:32-90]()
- [Common/Securities/Cash.cs:33-159]()
- [Common/Securities/SecurityManager.cs:30-65]()

## SecurityPortfolioManager

The `SecurityPortfolioManager` class is the central portfolio management component, accessed via `algorithm.Portfolio` in user code. It groups popular properties and makes them accessible through one interface [Common/Securities/SecurityPortfolioManager.cs:32-35]().

### Construction

`SecurityPortfolioManager` is initialized with references to the `SecurityManager` and `SecurityTransactionManager`. By default, it initializes with $100,000 in the account currency [Common/Securities/SecurityPortfolioManager.cs:86-100]().

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `CashBook` | `CashBook` | Settled cash balances in all currencies [Common/Securities/SecurityPortfolioManager.cs:76-76]() |
| `UnsettledCashBook` | `CashBook` | Unsettled cash from recent transactions [Common/Securities/SecurityPortfolioManager.cs:81-81]() |
| `Securities` | `SecurityManager` | Reference to the algorithm's securities collection [Common/Securities/SecurityPortfolioManager.cs:50-50]() |
| `Transactions` | `SecurityTransactionManager` | Reference to the transaction manager [Common/Securities/SecurityPortfolioManager.cs:55-55]() |
| `Positions` | `SecurityPositionGroupModel` | Position grouping model for margin calculations [Common/Securities/SecurityPortfolioManager.cs:60-71]() |
| `MarginCallModel` | `IMarginCallModel` | Model for handling margin calls [Common/Securities/SecurityPortfolioManager.cs:92-92]() |
| `TotalPortfolioValue` | `decimal` | Total value including cash and holdings [Common/Securities/SecurityPortfolioManager.cs:429-478]() |

### Portfolio Value Caching

The `TotalPortfolioValue` property uses thread-safe caching via `_totalPortfolioValueLock` and `_isTotalPortfolioValueValid` [Common/Securities/SecurityPortfolioManager.cs:39-41](). When market data updates or fills occur, `InvalidateTotalPortfolioValue()` marks the cache as stale, triggering recalculation on next access [Common/Securities/SecurityPortfolioManager.cs:509-512]().

Sources:
- [Common/Securities/SecurityPortfolioManager.cs:35-123]()
- [Common/Securities/SecurityPortfolioManager.cs:429-512]()

## Cash Management

### CashBook

The `CashBook` class serves as a collection of `Cash` objects. It implements `ICurrencyConverter` to provide conversion services between any two currencies in the book [Common/Securities/CashBook.cs:32-33]().

The account currency (e.g., USD) is set when initializing the portfolio and serves as the base currency for all calculations [Common/Securities/CashBook.cs:45-64]().

**CashBook and Conversion Logic**

```mermaid
flowchart TD
    subgraph "CashBook Entities"
        CB["CashBook.cs"]
        AC["AccountCurrency"]
        TVAC["TotalValueInAccountCurrency"]
        
        CB --> AC
        CB --> TVAC
    end
    
    subgraph "Cash and Conversion"
        CASH["Cash.cs"]
        ICC["ICurrencyConversion.cs"]
        SCC["SecurityCurrencyConversion.cs"]
        CCC["ConstantCurrencyConversion.cs"]
        
        CASH --> ICC
        ICC -- implements -- SCC
        ICC -- implements -- CCC
    end
    
    TVAC -- aggregates -- CASH
```

Sources:
- [Common/Securities/CashBook.cs:32-90]()
- [Common/Securities/CashBook.cs:155-169]()

### Cash

The `Cash` class represents a holding of a specific currency. Each `Cash` instance tracks its amount and its `ICurrencyConversion` mechanism [Common/Securities/Cash.cs:33-35]().

Cash objects use different implementations of `ICurrencyConversion` to handle exchange rates:
1. `ConstantCurrencyConversion`: Uses a fixed conversion rate [Common/Securities/Cash.cs:158-158]().
2. `SecurityCurrencyConversion`: Uses market data from securities to determine rates [Common/Securities/Cash.cs:84-84]().

Sources:
- [Common/Securities/Cash.cs:33-142]()
- [Common/Securities/Cash.cs:164-167]()

## Portfolio Valuation and Metrics

### Total Portfolio Value Calculation

The `TotalPortfolioValue` is calculated by summing settled cash, unsettled cash, and the market value of holdings. LEAN carefully filters holdings to avoid double-counting currencies in Forex, Crypto, and CFD securities [Common/Securities/SecurityPortfolioManager.cs:433-474]().

1. **Cash**: Sum of `ValueInAccountCurrency` for all settled cash [Common/Securities/CashBook.cs:75-81]().
2. **Unsettled Cash**: Sum of `ValueInAccountCurrency` for all unsettled cash [Common/Securities/SecurityPortfolioManager.cs:440-440]().
3. **Holdings**: Market value of securities, excluding those where the security itself is the currency (Forex, Crypto) [Common/Securities/SecurityPortfolioManager.cs:445-455]().

Sources:
- [Common/Securities/SecurityPortfolioManager.cs:429-478]()
- [Common/Securities/CashBook.cs:75-81]()

## Margin Management

LEAN manages margin through `BuyingPowerModel` and its derivatives. 

### Buying Power Models

| Model | Purpose |
|-------|---------|
| `SecurityMarginModel` | Simple, constant margin model specifying percentages [Common/Securities/SecurityMarginModel.cs:21-21]() |
| `CashBuyingPowerModel` | Model for cash accounts (1x leverage only) [Common/Securities/CashBuyingPowerModel.cs:26-26]() |
| `FutureMarginModel` | Handles initial and maintenance margin for Futures |

### Margin Metrics

The `SecurityPortfolioManager` exposes key margin metrics:

*   **TotalMarginUsed**: The sum of margin requirements for all current positions [Common/Securities/SecurityPortfolioManager.cs:554-566]().
*   **MarginRemaining**: Calculated as `TotalPortfolioValue - TotalMarginUsed - UnsettledCash` [Common/Securities/SecurityPortfolioManager.cs:572-585]().

Sources:
- [Common/Securities/SecurityPortfolioManager.cs:554-585]()
- [Common/Securities/CashBuyingPowerModel.cs:41-45]()
- [Common/Securities/SecurityMarginModel.cs:39-46]()

## Unsettled Cash Management

LEAN tracks unsettled cash separately to handle settlement delays (e.g., T+2). When a `Cash` instance is added to the settled `CashBook`, a corresponding entry is created in the `UnsettledCashBook` [Common/Securities/SecurityPortfolioManager.cs:102-121]().

These two books share the same `ICurrencyConversion` instance to ensure conversion rates are synchronized between settled and unsettled balances [Common/Securities/SecurityPortfolioManager.cs:111-115]().

Sources:
- [Common/Securities/SecurityPortfolioManager.cs:94-123]()
- [Common/Securities/SecurityPortfolioManager.cs:328-338]()

## Currency Data Feeds

To provide real-time conversion rates, LEAN can automatically subscribe to the necessary currency pairs. The `CashBook.EnsureCurrencyDataFeeds` method iterates through all currencies and calls `Cash.EnsureCurrencyDataFeed` to add required internal subscriptions [Common/Securities/CashBook.cs:117-146]().

This process:
1. Identifies the required `Symbol` for conversion (e.g., EURUSD for EUR cash in a USD account).
2. Adds a `SubscriptionDataConfig` marked as `IsInternalFeed = true` [Common/Data/SubscriptionDataConfig.cs:82-82]().
3. Adds the security to the `SecurityManager` if not already present [Common/Securities/Cash.cs:212-336]().

Sources:
- [Common/Securities/CashBook.cs:117-146]()
- [Common/Securities/Cash.cs:212-336]()
- [Common/Data/SubscriptionDataConfig.cs:80-82]()

---

# Page: Buying Power and Margin Models

# Buying Power and Margin Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/CoveredAndProtectiveCallStrategiesAlgorithm.cs](Algorithm.CSharp/CoveredAndProtectiveCallStrategiesAlgorithm.cs)
- [Algorithm.CSharp/OptionOrdersOnSplitRegressionAlgorithm.cs](Algorithm.CSharp/OptionOrdersOnSplitRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionStrategyMarginCallEventsAlgorithm.cs](Algorithm.CSharp/OptionStrategyMarginCallEventsAlgorithm.cs)
- [Algorithm.CSharp/SingleLotOptionStrategyMarginCallRegressionAlgorithm.cs](Algorithm.CSharp/SingleLotOptionStrategyMarginCallRegressionAlgorithm.cs)
- [Algorithm.CSharp/SingleOptionPositionGroupBuyingPowerModelRegressionAlgorithm.cs](Algorithm.CSharp/SingleOptionPositionGroupBuyingPowerModelRegressionAlgorithm.cs)
- [Algorithm.Python/CoveredAndProtectiveCallStrategiesAlgorithm.py](Algorithm.Python/CoveredAndProtectiveCallStrategiesAlgorithm.py)
- [Algorithm.Python/CoveredAndProtectivePutStrategiesAlgorithm.py](Algorithm.Python/CoveredAndProtectivePutStrategiesAlgorithm.py)
- [Algorithm/QCAlgorithm.Trading.cs](Algorithm/QCAlgorithm.Trading.cs)
- [Common/Algorithm/Framework/Portfolio/PortfolioTarget.cs](Common/Algorithm/Framework/Portfolio/PortfolioTarget.cs)
- [Common/AlgorithmSettings.cs](Common/AlgorithmSettings.cs)
- [Common/Interfaces/IAlgorithmSettings.cs](Common/Interfaces/IAlgorithmSettings.cs)
- [Common/Orders/Fees/GDAXFeeModel.cs](Common/Orders/Fees/GDAXFeeModel.cs)
- [Common/Orders/OrderResponse.cs](Common/Orders/OrderResponse.cs)
- [Common/Orders/OrderResponseErrorCode.cs](Common/Orders/OrderResponseErrorCode.cs)
- [Common/Python/BuyingPowerModelPythonWrapper.cs](Common/Python/BuyingPowerModelPythonWrapper.cs)
- [Common/Securities/BuyingPowerModel.cs](Common/Securities/BuyingPowerModel.cs)
- [Common/Securities/BuyingPowerModelExtensions.cs](Common/Securities/BuyingPowerModelExtensions.cs)
- [Common/Securities/CashBuyingPowerModel.cs](Common/Securities/CashBuyingPowerModel.cs)
- [Common/Securities/DefaultMarginCallModel.cs](Common/Securities/DefaultMarginCallModel.cs)
- [Common/Securities/Future/FutureMarginModel.cs](Common/Securities/Future/FutureMarginModel.cs)
- [Common/Securities/IBuyingPowerModel.cs](Common/Securities/IBuyingPowerModel.cs)
- [Common/Securities/IMarginCallModel.cs](Common/Securities/IMarginCallModel.cs)
- [Common/Securities/Option/OptionMarginModel.cs](Common/Securities/Option/OptionMarginModel.cs)
- [Common/Securities/Option/OptionStrategies.cs](Common/Securities/Option/OptionStrategies.cs)
- [Common/Securities/Option/OptionStrategy.cs](Common/Securities/Option/OptionStrategy.cs)
- [Common/Securities/Option/OptionStrategyPositionGroupBuyingPowerModel.cs](Common/Securities/Option/OptionStrategyPositionGroupBuyingPowerModel.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyDefinition.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyDefinition.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitionMatch.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitionMatch.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitions.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitions.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinition.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinition.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinitionMatch.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinitionMatch.cs)
- [Common/Securities/Positions/PositionGroupBuyingPowerModel.cs](Common/Securities/Positions/PositionGroupBuyingPowerModel.cs)
- [Common/Securities/Positions/PositionGroupExtensions.cs](Common/Securities/Positions/PositionGroupExtensions.cs)
- [Common/Securities/SecurityExchange.cs](Common/Securities/SecurityExchange.cs)
- [Common/Securities/SecurityMarginModel.cs](Common/Securities/SecurityMarginModel.cs)
- [Tests/Algorithm/AlgorithmSetHoldingsTests.cs](Tests/Algorithm/AlgorithmSetHoldingsTests.cs)
- [Tests/Algorithm/AlgorithmSettingsTest.cs](Tests/Algorithm/AlgorithmSettingsTest.cs)
- [Tests/Algorithm/AlgorithmTradingTests.cs](Tests/Algorithm/AlgorithmTradingTests.cs)
- [Tests/Algorithm/CashModelAlgorithmTradingTests.cs](Tests/Algorithm/CashModelAlgorithmTradingTests.cs)
- [Tests/Algorithm/Framework/Portfolio/PortfolioTargetTests.cs](Tests/Algorithm/Framework/Portfolio/PortfolioTargetTests.cs)
- [Tests/Common/Securities/BuyingPowerModelComparator.cs](Tests/Common/Securities/BuyingPowerModelComparator.cs)
- [Tests/Common/Securities/BuyingPowerModelTests.cs](Tests/Common/Securities/BuyingPowerModelTests.cs)
- [Tests/Common/Securities/CashBuyingPowerModelTests.cs](Tests/Common/Securities/CashBuyingPowerModelTests.cs)
- [Tests/Common/Securities/FutureMarginBuyingPowerModelTests.cs](Tests/Common/Securities/FutureMarginBuyingPowerModelTests.cs)
- [Tests/Common/Securities/MarginCallModelTests.cs](Tests/Common/Securities/MarginCallModelTests.cs)
- [Tests/Common/Securities/OptionMarginBuyingPowerModelTests.cs](Tests/Common/Securities/OptionMarginBuyingPowerModelTests.cs)
- [Tests/Common/Securities/OptionStrategyPositionGroupBuyingPowerModelTests.cs](Tests/Common/Securities/OptionStrategyPositionGroupBuyingPowerModelTests.cs)
- [Tests/Common/Securities/Options/OptionStrategiesTests.cs](Tests/Common/Securities/Options/OptionStrategiesTests.cs)
- [Tests/Common/Securities/Options/StrategyMatcher/OptionStrategyLegPredicateTests.cs](Tests/Common/Securities/Options/StrategyMatcher/OptionStrategyLegPredicateTests.cs)
- [Tests/Common/Securities/PatternDayTradingMarginBuyingPowerModelTests.cs](Tests/Common/Securities/PatternDayTradingMarginBuyingPowerModelTests.cs)
- [Tests/Common/Securities/SecurityMarginModelTests.cs](Tests/Common/Securities/SecurityMarginModelTests.cs)
- [Tests/Python/SecurityCustomModelTests.cs](Tests/Python/SecurityCustomModelTests.cs)

</details>



## Purpose and Scope
This document details the architecture and implementation of the buying power and margin management subsystem in the LEAN Algorithmic Trading Engine. It covers the `IBuyingPowerModel` interface hierarchy, account-type-specific models (`SecurityMarginModel` and `CashBuyingPowerModel`), derivative margin calculations (options and futures), multi-leg position grouping (`PositionGroupBuyingPowerModel`), and margin call liquidation handling.

---

## 1. Buying Power Model Architecture (`IBuyingPowerModel`)
The LEAN engine abstracts all margin and purchasing capacity logic behind the `IBuyingPowerModel` interface. Every `Security` instance contains an assigned buying power model that evaluates order feasibility, calculates initial and maintenance margin requirements, tracks leverage, and determines maximum order quantities.

```mermaid
classDiagram
    direction TB
    class IBuyingPowerModel {
        <<interface>>
        +GetLeverage(Security security) decimal
        +SetLeverage(Security security, decimal leverage) void
        +GetInitialMarginRequirement(InitialMarginParameters parameters) InitialMargin
        +GetMaintenanceMargin(MaintenanceMarginParameters parameters) MaintenanceMargin
        +HasSufficientBuyingPowerForOrder(HasSufficientBuyingPowerForOrderParameters parameters) HasSufficientBuyingPowerForOrderResult
    }
    class BuyingPowerModel {
        #decimal RequiredFreeBuyingPowerPercent
        +GetLeverage(Security security) decimal
        +SetLeverage(Security security, decimal leverage) void
        +GetInitialMarginRequiredForOrder(InitialMarginRequiredForOrderParameters parameters) InitialMargin
        +HasSufficientBuyingPowerForOrder(HasSufficientBuyingPowerForOrderParameters parameters) HasSufficientBuyingPowerForOrderResult
    }
    class SecurityMarginModel {
        +SecurityMarginModel()
        +SecurityMarginModel(decimal initialMargin, decimal maintenanceMargin, decimal requiredFreeBuyingPowerPercent)
        +SecurityMarginModel(decimal leverage, decimal requiredFreeBuyingPowerPercent)
    }
    class CashBuyingPowerModel {
        +CashBuyingPowerModel()
        +GetLeverage(Security security) decimal
        +SetLeverage(Security security, decimal leverage) void
        +GetInitialMarginRequirement(InitialMarginParameters parameters) InitialMargin
        +HasSufficientBuyingPowerForOrder(HasSufficientBuyingPowerForOrderParameters parameters) HasSufficientBuyingPowerForOrderResult
    }

    IBuyingPowerModel <|.. BuyingPowerModel
    BuyingPowerModel <|-- SecurityMarginModel
    BuyingPowerModel <|-- CashBuyingPowerModel
```
*Sources:* `[Common/Securities/BuyingPowerModel.cs:27-117]()`, `[Common/Securities/SecurityMarginModel.cs:21-58]()`, `[Common/Securities/CashBuyingPowerModel.cs:26-61]()`

---

## 2. Cash vs. Margin Accounts

### Margin Accounts (`SecurityMarginModel`)
Margin accounts permit leveraged trading by requiring only a fraction of the total asset value to be held as collateral. The `SecurityMarginModel` class initializes margin thresholds using fixed ratios or leverage multipliers (`1 / leverage`).
* **Initial Margin Requirement:** The percentage of an order's absolute cost that must be free in cash to submit the order [Common/Securities/BuyingPowerModel.cs:54-55]().
* **Maintenance Margin Requirement:** The percentage of holding value required to maintain the open position without triggering a margin call [Common/Securities/BuyingPowerModel.cs:56-57]().

### Cash Accounts (`CashBuyingPowerModel`)
Cash accounts prohibit leverage (leverage is strictly fixed at `1m`) and short selling of equities or unsupported base currencies. The `CashBuyingPowerModel` verifies that account cash balances in the appropriate quote or base currency fully cover the trade value plus fees before order execution.

```mermaid
flowchart TD
    A["Order Request Submitted"] --> B{"Account Type?"}
    B -- "Margin" --> C["Calculate Initial Margin via SecurityMarginModel"]
    B -- "Cash" --> D["Verify Full Quote/Base Currency Balance via CashBuyingPowerModel"]
    C --> E{"Sufficient Free Buying Power?"}
    D --> E
    E -- "Yes" --> F["Order Accepted"]
    E -- "No" --> G["Reject Order: InsufficientBuyingPower"]
```
*Sources:* `[Common/Securities/SecurityMarginModel.cs:21-58]`, `[Common/Securities/CashBuyingPowerModel.cs:26-149]`, `[Common/Orders/OrderResponseErrorCode.cs:38-42]()`

---

## 3. Derivative Margin Models (Options and Futures)

Options and futures employ specialized risk-based models to calculate margin requirements:
* **Option Margin Model (`OptionMarginModel`):** Evaluates naked short options, covered options, and spread components by incorporating underlying asset prices, strike prices, contract multipliers, out-of-the-money amounts, and volatility parameters.
* **Future Margin Model (`FutureMarginModel`):** Pulls initial and maintenance margin rates directly from exchange rules or the `SymbolPropertiesDatabase`, factoring in contract multipliers and intraday/overnight margin variations.

---

## 4. Position Groups and Multi-Leg Strategies

When trading multi-leg instruments such as option spreads (e.g., vertical spreads, iron condors, covered calls), individual leg margins can be overly punitive if evaluated in isolation. LEAN groups correlated positions into a `PositionGroup` and evaluates them using `PositionGroupBuyingPowerModel` and `OptionStrategyPositionGroupBuyingPowerModel`.

```mermaid
flowchart TD
    subgraph CodeEntitySpace ["Strategy Execution and Grouping"]
        OP["OptionStrategies.CoveredCall()"] --> OS["OptionStrategy"]
        OS --> OSP["OptionStrategyPositionGroupBuyingPowerModel"]
        OSP -->|GetMaintenanceMargin| MM["Calculate Strategy-Specific Margin (e.g. Covered Call Rule)"]
    end
    subgraph NaturalLanguageSpace ["Algorithmic Trading Logic"]
        NL1["Buy Covered Call Strategy"] --> NL2["Group Options + Underlying Stock"]
        NL2 --> NL3["Apply Exchange-Level Portfolio Margining Rules"]
    end
```
*Sources:* `[Common/Securities/Option/OptionStrategies.cs:46-70]`, `[Common/Securities/Option/OptionStrategyPositionGroupBuyingPowerModel.cs:32-110]()`

---

## 5. Margin Call Handling

When adverse price movements reduce a portfolio's free margin below required thresholds, the `MarginCallModel` intervenes during the algorithm time-step execution loop.

```mermaid
sequenceDiagram
    participant AM as AlgorithmManager
    participant PM as SecurityPortfolioManager
    participant MCM as DefaultMarginCallModel
    participant TX as SecurityTransactionManager

    AM->>PM: Scan Portfolio Margins
    PM->>MCM: GetMarginCallOrders(portfolio)
    MCM-->>PM: Return List of Liquidating Order Requests
    PM->>TX: Execute Margin Call Liquidation Orders
    TX-->>AM: Update Portfolio Holdings
```
*Sources:* `[Common/Securities/DefaultMarginCallModel.cs:1-50]()`, `[Tests/Common/Securities/MarginCallModelTests.cs:1-40]()`

The `DefaultMarginCallModel` generates market liquidation orders for open positions, prioritizing the most distressed or largest margin-deficit assets to restore portfolio leverage within allowable regulatory and algorithm boundaries.

---

# Page: Options Modelling and Strategies

# Options Modelling and Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/AddRemoveOptionUniverseRegressionAlgorithm.cs](Algorithm.CSharp/AddRemoveOptionUniverseRegressionAlgorithm.cs)
- [Algorithm.CSharp/BacktestingBrokerageRegressionAlgorithm.cs](Algorithm.CSharp/BacktestingBrokerageRegressionAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateOptionStrategyAlgorithm.cs](Algorithm.CSharp/BasicTemplateOptionStrategyAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateOptionsAlgorithm.cs](Algorithm.CSharp/BasicTemplateOptionsAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateOptionsFilterUniverseAlgorithm.cs](Algorithm.CSharp/BasicTemplateOptionsFilterUniverseAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateOptionsFrameworkAlgorithm.cs](Algorithm.CSharp/BasicTemplateOptionsFrameworkAlgorithm.cs)
- [Algorithm.CSharp/CoveredAndProtectiveCallStrategiesAlgorithm.cs](Algorithm.CSharp/CoveredAndProtectiveCallStrategiesAlgorithm.cs)
- [Algorithm.CSharp/CustomOptionPriceModelRegressionAlgorithm.cs](Algorithm.CSharp/CustomOptionPriceModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionChainConsistencyRegressionAlgorithm.cs](Algorithm.CSharp/OptionChainConsistencyRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionChainStrategyFiltersRegressionAlgorithm.cs](Algorithm.CSharp/OptionChainStrategyFiltersRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionExerciseAssignRegressionAlgorithm.cs](Algorithm.CSharp/OptionExerciseAssignRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionFilterReturnsNullRegressionAlgorithm.cs](Algorithm.CSharp/OptionFilterReturnsNullRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionOpenInterestRegressionAlgorithm.cs](Algorithm.CSharp/OptionOpenInterestRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionRenameRegressionAlgorithm.cs](Algorithm.CSharp/OptionRenameRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionSplitRegressionAlgorithm.cs](Algorithm.CSharp/OptionSplitRegressionAlgorithm.cs)
- [Algorithm.CSharp/OptionStrategyMarginCallEventsAlgorithm.cs](Algorithm.CSharp/OptionStrategyMarginCallEventsAlgorithm.cs)
- [Algorithm.CSharp/SingleLotOptionStrategyMarginCallRegressionAlgorithm.cs](Algorithm.CSharp/SingleLotOptionStrategyMarginCallRegressionAlgorithm.cs)
- [Algorithm.CSharp/SingleOptionPositionGroupBuyingPowerModelRegressionAlgorithm.cs](Algorithm.CSharp/SingleOptionPositionGroupBuyingPowerModelRegressionAlgorithm.cs)
- [Algorithm.Python/CoveredAndProtectiveCallStrategiesAlgorithm.py](Algorithm.Python/CoveredAndProtectiveCallStrategiesAlgorithm.py)
- [Algorithm.Python/CoveredAndProtectivePutStrategiesAlgorithm.py](Algorithm.Python/CoveredAndProtectivePutStrategiesAlgorithm.py)
- [Algorithm.Python/CustomOptionPriceModelRegressionAlgorithm.py](Algorithm.Python/CustomOptionPriceModelRegressionAlgorithm.py)
- [Algorithm.Python/OptionChainStrategyFiltersRegressionAlgorithm.py](Algorithm.Python/OptionChainStrategyFiltersRegressionAlgorithm.py)
- [Algorithm.Python/OptionFilterReturnsNullRegressionAlgorithm.py](Algorithm.Python/OptionFilterReturnsNullRegressionAlgorithm.py)
- [Common/Data/Market/BaseChain.cs](Common/Data/Market/BaseChain.cs)
- [Common/Data/Market/Greeks.cs](Common/Data/Market/Greeks.cs)
- [Common/Data/Market/OptionChain.Filters.cs](Common/Data/Market/OptionChain.Filters.cs)
- [Common/Data/Market/OptionChain.cs](Common/Data/Market/OptionChain.cs)
- [Common/Data/Market/OptionContract.cs](Common/Data/Market/OptionContract.cs)
- [Common/Data/UniverseSelection/OptionUniverse.cs](Common/Data/UniverseSelection/OptionUniverse.cs)
- [Common/Interfaces/ISecurityPrice.cs](Common/Interfaces/ISecurityPrice.cs)
- [Common/Orders/OptionExercise/DefaultExerciseModel.cs](Common/Orders/OptionExercise/DefaultExerciseModel.cs)
- [Common/Python/OptionPriceModelPythonWrapper.cs](Common/Python/OptionPriceModelPythonWrapper.cs)
- [Common/Securities/ContractSecurityFilterUniverse.cs](Common/Securities/ContractSecurityFilterUniverse.cs)
- [Common/Securities/DefaultMarginCallModel.cs](Common/Securities/DefaultMarginCallModel.cs)
- [Common/Securities/EmptyContractFilter.cs](Common/Securities/EmptyContractFilter.cs)
- [Common/Securities/FuncSecurityDerivativeFilter.cs](Common/Securities/FuncSecurityDerivativeFilter.cs)
- [Common/Securities/Future/FutureFilterUniverse.cs](Common/Securities/Future/FutureFilterUniverse.cs)
- [Common/Securities/IDerivativeSecurityFilter.cs](Common/Securities/IDerivativeSecurityFilter.cs)
- [Common/Securities/IDerivativeSecurityFilterUniverse.cs](Common/Securities/IDerivativeSecurityFilterUniverse.cs)
- [Common/Securities/IMarginCallModel.cs](Common/Securities/IMarginCallModel.cs)
- [Common/Securities/Option/CurrentPriceOptionPriceModel.cs](Common/Securities/Option/CurrentPriceOptionPriceModel.cs)
- [Common/Securities/Option/IOptionContractFilters.cs](Common/Securities/Option/IOptionContractFilters.cs)
- [Common/Securities/Option/IOptionPriceModel.cs](Common/Securities/Option/IOptionPriceModel.cs)
- [Common/Securities/Option/IQLDividendYieldEstimator.cs](Common/Securities/Option/IQLDividendYieldEstimator.cs)
- [Common/Securities/Option/IQLRiskFreeRateEstimator.cs](Common/Securities/Option/IQLRiskFreeRateEstimator.cs)
- [Common/Securities/Option/IQLUnderlyingVolatilityEstimator.cs](Common/Securities/Option/IQLUnderlyingVolatilityEstimator.cs)
- [Common/Securities/Option/OptionChainFilterUniverse.cs](Common/Securities/Option/OptionChainFilterUniverse.cs)
- [Common/Securities/Option/OptionFilterUniverse.cs](Common/Securities/Option/OptionFilterUniverse.cs)
- [Common/Securities/Option/OptionPriceModel.cs](Common/Securities/Option/OptionPriceModel.cs)
- [Common/Securities/Option/OptionPriceModelParameters.cs](Common/Securities/Option/OptionPriceModelParameters.cs)
- [Common/Securities/Option/OptionPriceModelResult.cs](Common/Securities/Option/OptionPriceModelResult.cs)
- [Common/Securities/Option/OptionPriceModels.cs](Common/Securities/Option/OptionPriceModels.cs)
- [Common/Securities/Option/OptionStrategies.cs](Common/Securities/Option/OptionStrategies.cs)
- [Common/Securities/Option/OptionStrategy.cs](Common/Securities/Option/OptionStrategy.cs)
- [Common/Securities/Option/OptionStrategyPositionGroupBuyingPowerModel.cs](Common/Securities/Option/OptionStrategyPositionGroupBuyingPowerModel.cs)
- [Common/Securities/Option/QLOptionPriceModel.cs](Common/Securities/Option/QLOptionPriceModel.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyDefinition.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyDefinition.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitionMatch.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitionMatch.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitions.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitions.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinition.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinition.cs)
- [Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinitionMatch.cs](Common/Securities/Option/StrategyMatcher/OptionStrategyLegDefinitionMatch.cs)
- [Common/Securities/Positions/PositionGroupBuyingPowerModel.cs](Common/Securities/Positions/PositionGroupBuyingPowerModel.cs)
- [Common/Securities/Positions/PositionGroupExtensions.cs](Common/Securities/Positions/PositionGroupExtensions.cs)
- [Engine/DataFeeds/BacktestingChainProvider.cs](Engine/DataFeeds/BacktestingChainProvider.cs)
- [Engine/DataFeeds/TimeSlice.cs](Engine/DataFeeds/TimeSlice.cs)
- [Engine/DataFeeds/TimeSliceFactory.cs](Engine/DataFeeds/TimeSliceFactory.cs)
- [Indicators/GreeksIndicators.cs](Indicators/GreeksIndicators.cs)
- [Tests/Algorithm/AlgorithmChainsTests.cs](Tests/Algorithm/AlgorithmChainsTests.cs)
- [Tests/Common/Data/Market/OptionChainTests.cs](Tests/Common/Data/Market/OptionChainTests.cs)
- [Tests/Common/Securities/BuyingPowerModelComparator.cs](Tests/Common/Securities/BuyingPowerModelComparator.cs)
- [Tests/Common/Securities/FutureFilterTests.cs](Tests/Common/Securities/FutureFilterTests.cs)
- [Tests/Common/Securities/OptionFilterTests.cs](Tests/Common/Securities/OptionFilterTests.cs)
- [Tests/Common/Securities/OptionPriceModelTests.cs](Tests/Common/Securities/OptionPriceModelTests.cs)
- [Tests/Common/Securities/OptionStrategyPositionGroupBuyingPowerModelTests.cs](Tests/Common/Securities/OptionStrategyPositionGroupBuyingPowerModelTests.cs)
- [Tests/Common/Securities/Options/OptionFilterUniverseTests.cs](Tests/Common/Securities/Options/OptionFilterUniverseTests.cs)
- [Tests/Common/Securities/Options/OptionStrategiesTests.cs](Tests/Common/Securities/Options/OptionStrategiesTests.cs)
- [Tests/Engine/DataFeeds/TimeSliceTests.cs](Tests/Engine/DataFeeds/TimeSliceTests.cs)
- [Tests/Python/PythonOptionTests.cs](Tests/Python/PythonOptionTests.cs)
- [Tests/ToolBox/RandomDataGenerator/OptionPriceModelPriceGeneratorTests.cs](Tests/ToolBox/RandomDataGenerator/OptionPriceModelPriceGeneratorTests.cs)
- [ToolBox/RandomDataGenerator/OptionPriceModelPriceGenerator.cs](ToolBox/RandomDataGenerator/OptionPriceModelPriceGenerator.cs)

</details>



## Purpose and Scope
This page covers LEAN's options modelling architecture, valuation pricing engines (`QLOptionPriceModel`), Greeks calculations, option chain universes, contract filtering, pre-built option strategies via `OptionStrategies`, and the position matching subsystem (`OptionStrategyDefinitions` and the strategy matcher).

---

## 1. Option Pricing Models and Greeks

LEAN integrates with QLNet (a C# port of QuantLib) to provide robust option pricing models via `QLOptionPriceModel`. This model evaluates option contracts to compute theoretical prices, Implied Volatility (IV), and Greeks (`Delta`, `Gamma`, `Vega`, `Theta`, `Lambda`) [Common/Securities/Option/QLOptionPriceModel.cs]().

### Key Pricing Classes
- `IOptionPriceModel`: The core interface implemented by pricing models.
- `QLOptionPriceModel`: Provides QuantLib-backed pricing engines for European and American options [Common/Securities/Option/QLOptionPriceModel.cs]().
- `OptionPriceModels`: Factory class providing convenience methods like `OptionPriceModels.BlackScholes()`, `OptionPriceModels.BinomialStandard()`, etc. [Tests/Common/Securities/OptionPriceModelTests.cs]().
- `Greeks`: Data container for option sensitivities (Delta, Gamma, Vega, Theta, Rho) [Common/Data/Market/Greeks.cs]().

```mermaid
title "Option Pricing Architecture"
graph TD
    QCAlgorithm["QCAlgorithm"] -->|"Evaluates Contracts"| OptionContract["OptionContract"]
    OptionContract -->|"Uses"| IOptionPriceModel["IOptionPriceModel"]
    IOptionPriceModel -->|"Implemented by"| QLOptionPriceModel["QLOptionPriceModel"]
    QLOptionPriceModel -->|"Wraps QLNet"| GeneralizedBlackScholesProcess["GeneralizedBlackScholesProcess"]
    QLOptionPriceModel -->|"Computes"| OptionPriceModelResult["OptionPriceModelResult"]
    OptionPriceModelResult -->|"Populates"| Greeks["Greeks"]
    OptionPriceModelResult -->|"Populates"| ImpliedVolatility["ImpliedVolatility"]
```

Sources:
- `Common/Securities/Option/QLOptionPriceModel.cs`
- `Common/Data/Market/OptionContract.cs`
- `Common/Data/Market/Greeks.cs`

---

## 2. Option Chains and Filter Universes

Option chains are managed dynamically through option universes. When an option is added via `AddOption()`, LEAN creates an `OptionUniverse` subscription that feeds option contract data into `OptionFilterUniverse` [Common/Securities/Option/OptionFilterUniverse.cs]().

### Filtering Fluent API
Algorithms can filter contract chains fluently inside `SetFilter()`:
- `StandardsOnly()` / `IncludeWeeklys()`: Controls expiration types (`ContractExpirationType`) [Common/Securities/ContractSecurityFilterUniverse.cs]().
- `Strikes(min, max)`: Filters contracts relative to the underlying price by strike count offset [Algorithm.CSharp/BasicTemplateOptionStrategyAlgorithm.cs]().
- `Expiration(minDTE, maxDTE)`: Filters by days to expiration.

```mermaid
title "Option Filter Universe Flow"
graph LR
    UniverseSelection["Universe Selection Engine"] -->|"Feeds Contracts"| OptionFilterUniverse["OptionFilterUniverse"]
    OptionFilterUniverse -->|"ApplyTypesFilter()"| FilterType["Standards / Weeklys"]
    FilterType -->|"Strikes()"| FilterStrikes["Strike Range Filter"]
    FilterStrikes -->|"Expiration()"| FilterExpiry["DTE Expiration Filter"]
    FilterExpiry -->|"Returns Subscriptions"| FilteredChain["Filtered Option Chain"]
```

Sources:
- `Common/Securities/Option/OptionFilterUniverse.cs`
- `Common/Securities/ContractSecurityFilterUniverse.cs`
- `Algorithm.CSharp/BasicTemplateOptionStrategyAlgorithm.cs`

---

## 3. Option Strategies and Strategy Matcher

LEAN provides pre-built multi-leg option strategies via the `OptionStrategies` static class (e.g., `Straddle`, `Strangle`, `VerticalSpread`, `CoveredCall`) [Common/Securities/Option/OptionStrategies.cs](). These strategy objects can be traded directly via `Algorithm.Buy(OptionStrategy strategy, int quantity)` [Common/Securities/Option/OptionStrategies.cs]().

### Position Grouping and Margin Models
When option strategies are executed, LEAN uses `OptionStrategyPositionGroupBuyingPowerModel` to evaluate margin requirements and risk across the entire position group rather than treating legs independently [Tests/Common/Securities/OptionStrategyPositionGroupBuyingPowerModelTests.cs](). The strategy matcher identifies existing portfolio holdings that match known option strategy definitions (`OptionStrategyDefinitions`) [Tests/Common/Securities/OptionStrategyPositionGroupBuyingPowerModelTests.cs]().

```mermaid
title "Option Strategy and Portfolio Margin Flow"
graph TD
    OptionStrategies["OptionStrategies Factory"] -->|"Builds Strategy"| OptionStrategy["OptionStrategy"]
    OptionStrategy -->|"Submitted via"| QCAlgorithm["QCAlgorithm.Buy/Sell"]
    QCAlgorithm -->|"Processed by"| TransactionHandler["BrokerageTransactionHandler"]
    TransactionHandler -->|"Validated by"| StrategyModel["OptionStrategyPositionGroupBuyingPowerModel"]
    StrategyModel -->|"Evaluates Legs via"| StrategyMatcher["Strategy Matcher / Definitions"]
```

Sources:
- `Common/Securities/Option/OptionStrategies.cs`
- `Tests/Common/Securities/OptionStrategyPositionGroupBuyingPowerModelTests.cs`
- `Common/Securities/Option/StrategyMatcher/OptionStrategyDefinitions.cs`

---

# Page: Infrastructure and Configuration

# Infrastructure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Common/Parameters/ParameterAttribute.cs](Common/Parameters/ParameterAttribute.cs)
- [Configuration/Config.cs](Configuration/Config.cs)
- [Tests/Common/Parameters/ParameterAttributeTests.cs](Tests/Common/Parameters/ParameterAttributeTests.cs)
- [Tests/Configuration/ConfigTests.cs](Tests/Configuration/ConfigTests.cs)

</details>



## Purpose and Scope

This page documents LEAN's supporting infrastructure systems, including configuration management, utility libraries, logging, and messaging frameworks. These components provide foundational services that enable the core engine, data systems, and algorithm execution layers to function reliably.

For specific algorithm development tools like scheduling and indicators, see [Core Algorithm Framework](#2). For data handling infrastructure, see [Data System](#4). For engine initialization and runtime coordination, see [Engine and Execution](#3).

---

## Configuration System

LEAN uses a centralized configuration system based on `config.json` and the `Config` static class. Configuration values are accessed throughout the codebase via key-value lookups, with support for type-safe retrieval, environment variable overrides, and command-line argument merging.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Infrastructure"
        ConfigClass["Config [Configuration/Config.cs]<br/>Static configuration access"]
        ConfigJSON["config.json<br/>Default settings file"]
        Settings["Settings (JObject)<br/>Internal JSON representation"]
    end
    
    subgraph "Input Sources"
        CLI["CLI Arguments<br/>MergeCommandLineArgumentsWithConfiguration()"]
        Env["Environment<br/>GetEnvironment()"]
        Files["Custom Config Files<br/>SetConfigurationFile()"]
    end
    
    subgraph "Consumers"
        Engine["Lean Engine<br/>Setup, Results, DataFeed"]
        Logging["Logging System<br/>LogHandler selection"]
        Composer["Composer Class<br/>Plugin discovery"]
    end
    
    CLI --> ConfigClass
    Env --> ConfigClass
    Files --> ConfigClass
    ConfigJSON --> Settings
    ConfigClass --> Settings
    
    Settings -.provides settings to.-> Engine
    Settings -.provides settings to.-> Logging
    Settings -.provides settings to.-> Composer
```

**Sources:** [Configuration/Config.cs:31-34](), [Configuration/Config.cs:57-71](), [Common/Util/Composer.cs:41-46]()

### Configuration Access and Parameters

The `Config` class provides methods for retrieving values with default fallbacks and type conversion. It also supports "flattening" hierarchical environments into a single key-value set [Tests/Configuration/ConfigTests.cs:72-105]().

Beyond global settings, LEAN uses the `ParameterAttribute` to inject values directly into algorithm fields and properties from an `AlgorithmNodePacket` [Common/Parameters/ParameterAttribute.cs:29-31]().

| Method / Component | Description |
|---|---|
| `Config.Get(key, default)` | Basic string retrieval [Configuration/Config.cs:141-156]() |
| `Config.MergeCommandLineArgumentsWithConfiguration()` | Overlays CLI args onto JSON settings [Configuration/Config.cs:57-71]() |
| `ParameterAttribute.ApplyAttributes()` | Uses reflection to set algorithm parameters [Common/Parameters/ParameterAttribute.cs:58-117]() |
| `Config.Flatten()` | Collapses nested environment settings into a flat object [Tests/Configuration/ConfigTests.cs:94]() |

For details, see [Configuration System](#7.1).

---

## Extensions and Utilities

LEAN includes a robust set of utility classes, most notably the `Composer` for plugin discovery and `Extensions` for general data manipulation.

### Composer and MEF
The `Composer` class is a light wrapper around the Managed Extensibility Framework (MEF) `CompositionContainer` [Common/Util/Composer.cs:57-60](). It is responsible for loading assemblies from the `plugin-directory` or `composer-dll-directory` and resolving exported types [Common/Util/Composer.cs:40-44]().

**Sources:** [Common/Util/Composer.cs:38-46](), [Tests/Common/Util/ComposerTests.cs:42-49]()

For details, see [Extensions and Utilities](#7.2).

---

## Logging and Messaging

LEAN's logging framework is built around the `ILogHandler` interface, allowing for pluggable output destinations. The static `Log` class acts as the primary entry point for the entire engine.

### Logging Architecture

```mermaid
graph TB
    subgraph "Logging Entry [Log.cs]"
        LogTrace["Log.Trace()"]
        LogDebug["Log.Debug()"]
        LogError["Log.Error()"]
    end
    
    subgraph "Handlers [ILogHandler]"
        Console["ConsoleLogHandler<br/>Standard Out/Error"]
        File["FileLogHandler<br/>log.txt"]
        Composite["CompositeLogHandler<br/>Multiple destinations"]
    end
    
    LogTrace --> Console
    LogDebug --> Console
    LogError --> Console
    
    LogTrace --> File
    LogError --> File
```

**Sources:** [Logging/Log.cs:28-35](), [Logging/ConsoleLogHandler.cs:25-30](), [Logging/FileLogHandler.cs:25-30]()

### Error Handling and Python Interpretation
LEAN includes specialized "interpreters" to convert complex exceptions (especially from Python) into human-readable messages. Examples include `NoMethodMatchPythonExceptionInterpreter` and `InvalidTokenPythonExceptionInterpreter` [Tests/Common/Exceptions/NoMethodMatchPythonExceptionInterpreterTests.cs:55-60](), [Tests/Common/Exceptions/InvalidTokenPythonExceptionInterpreterTests.cs:52-56]().

For details, see [Logging and Messaging](#7.3).

---

## Optimizer System

The Optimizer system allows for automated parameter tuning by running multiple backtests across a defined parameter space. It utilizes the `LeanOptimizer` base class and various strategies like `GridSearch`.

- **Strategies**: Define how the parameter space is traversed.
- **Objectives**: Define the target metric (e.g., Sharpe Ratio) and constraints (e.g., Max Drawdown).
- **Launcher**: The `Optimizer.Launcher` serves as the entry point for starting optimization jobs.

For details, see [Optimizer System](#7.4).

---

## ToolBox and Data Downloader

The ToolBox is a collection of CLI utilities designed for data management tasks. It bridges the gap between raw data providers and LEAN's required format.

### ToolBox Workflow

```mermaid
graph LR
    subgraph "Data Sources"
        Brokerage["Brokerage API<br/>IDataQueueHandler"]
        RawFiles["Raw CSV/JSON<br/>AlgoSeek/IQFeed"]
    end
    
    subgraph "ToolBox Utilities"
        Downloader["DownloaderDataProvider<br/>Fetch data"]
        Converter["AlgoSeekFuturesConverter<br/>Process format"]
        Writer["LeanDataWriter<br/>Write to disk"]
    end
    
    subgraph "Output"
        LeanData["/Data/symbol.zip<br/>LEAN Format"]
    end
    
    Brokerage --> Downloader
    RawFiles --> Converter
    Downloader --> Writer
    Converter --> Writer
    Writer --> LeanData
```

**Sources:** [Configuration/Config.cs:94-100](), [Common/Parameters/ParameterAttribute.cs:21-23]()

For details, see [ToolBox and Data Downloader](#7.5).

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Brokerages/DefaultConnectionHandler.cs](Brokerages/DefaultConnectionHandler.cs)
- [Brokerages/IConnectionHandler.cs](Brokerages/IConnectionHandler.cs)
- [Common/Brokerages/BrokerageName.cs](Common/Brokerages/BrokerageName.cs)
- [Common/Brokerages/IBrokerageModel.cs](Common/Brokerages/IBrokerageModel.cs)
- [Common/Interfaces/IJobQueueHandler.cs](Common/Interfaces/IJobQueueHandler.cs)
- [Common/Isolator.cs](Common/Isolator.cs)
- [Common/IsolatorLimitResult.cs](Common/IsolatorLimitResult.cs)
- [Common/OS.cs](Common/OS.cs)
- [Common/Parameters/ParameterAttribute.cs](Common/Parameters/ParameterAttribute.cs)
- [Common/Python/PythonInitializer.cs](Common/Python/PythonInitializer.cs)
- [Common/Util/WorkerThread.cs](Common/Util/WorkerThread.cs)
- [Configuration/ApplicationParser.cs](Configuration/ApplicationParser.cs)
- [Configuration/CommandLineOption.cs](Configuration/CommandLineOption.cs)
- [Configuration/Config.cs](Configuration/Config.cs)
- [Configuration/LeanArgumentParser.cs](Configuration/LeanArgumentParser.cs)
- [Configuration/OptimizerArgumentParser.cs](Configuration/OptimizerArgumentParser.cs)
- [Engine/LeanEngineAlgorithmHandlers.cs](Engine/LeanEngineAlgorithmHandlers.cs)
- [Engine/LeanEngineSystemHandlers.cs](Engine/LeanEngineSystemHandlers.cs)
- [Indicators/RelativeMovingAverage.cs](Indicators/RelativeMovingAverage.cs)
- [Launcher/Program.cs](Launcher/Program.cs)
- [Launcher/QuantConnect.Lean.Launcher.csproj](Launcher/QuantConnect.Lean.Launcher.csproj)
- [Launcher/config.json](Launcher/config.json)
- [Optimizer.Launcher/ConsoleLeanOptimizer.cs](Optimizer.Launcher/ConsoleLeanOptimizer.cs)
- [Optimizer.Launcher/Program.cs](Optimizer.Launcher/Program.cs)
- [Optimizer.Launcher/Properties/AssemblyInfo.cs](Optimizer.Launcher/Properties/AssemblyInfo.cs)
- [Optimizer/LeanOptimizer.cs](Optimizer/LeanOptimizer.cs)
- [Optimizer/Properties/AssemblyInfo.cs](Optimizer/Properties/AssemblyInfo.cs)
- [Optimizer/Strategies/EulerSearchOptimizationStrategy.cs](Optimizer/Strategies/EulerSearchOptimizationStrategy.cs)
- [Optimizer/Strategies/StepBaseOptimizationStrategy.cs](Optimizer/Strategies/StepBaseOptimizationStrategy.cs)
- [Tests/AlgorithmFactory/LoaderTests.cs](Tests/AlgorithmFactory/LoaderTests.cs)
- [Tests/Common/BrokerageNameTests.cs](Tests/Common/BrokerageNameTests.cs)
- [Tests/Common/IsolatorTests.cs](Tests/Common/IsolatorTests.cs)
- [Tests/Common/OSTests.cs](Tests/Common/OSTests.cs)
- [Tests/Common/Parameters/ParameterAttributeTests.cs](Tests/Common/Parameters/ParameterAttributeTests.cs)
- [Tests/Configuration/ApplicationParserTests.cs](Tests/Configuration/ApplicationParserTests.cs)
- [Tests/Configuration/ConfigTests.cs](Tests/Configuration/ConfigTests.cs)
- [Tests/Indicators/RelativeMovingAverageTests.cs](Tests/Indicators/RelativeMovingAverageTests.cs)
- [Tests/Optimizer/ConsoleLeanOptimizerTests.cs](Tests/Optimizer/ConsoleLeanOptimizerTests.cs)
- [Tests/Optimizer/FakeLeanOptimizer.cs](Tests/Optimizer/FakeLeanOptimizer.cs)
- [Tests/Optimizer/Strategies/EulerSearchOptimizationStrategyTests.cs](Tests/Optimizer/Strategies/EulerSearchOptimizationStrategyTests.cs)
- [Tests/Optimizer/Strategies/OptimizationStrategyTests.cs](Tests/Optimizer/Strategies/OptimizationStrategyTests.cs)
- [Tests/TestData/spy_with_rma.csv](Tests/TestData/spy_with_rma.csv)

</details>



## Purpose and Scope

The Configuration System in LEAN manages all runtime parameters and settings that control algorithm execution, data sources, brokerage connections, and system behavior. This document covers the `Config` class, the `config.json` structure, environment variables, command-line arguments via `LeanArgumentParser`, and how configuration flows through the LEAN engine.

Sources: [Launcher/config.json:1-9](), [Launcher/Program.cs:55-58](), [Configuration/Config.cs:26-31]()

## Overview and Configuration Architecture

LEAN's configuration system provides a centralized mechanism for controlling all aspects of algorithm execution through three primary sources:

1.  **`config.json` file** - The primary configuration file containing algorithm settings, data paths, and execution parameters [Launcher/config.json:1-9]().
2.  **Environment variables** - System-level settings like Python DLL paths and data directories.
3.  **Command-line arguments** - Runtime overrides for specific configuration values, merged at startup [Launcher/Program.cs:55-58]().

The following diagram bridges natural language configuration inputs to their concrete code entities in the `QuantConnect.Configuration` namespace.

**Configuration Sources to Code Entities**
```mermaid
graph TB
    subgraph "Natural Language Space"
        JSONConfig[""JSON Configuration File (config.json)""]
        CommandLine[""Command Line Arguments (--config, etc.)""]
    end
    
    subgraph "Code Entity Space"
        Parser[""QuantConnect.Configuration.LeanArgumentParser""]
        ConfigClass[""QuantConnect.Configuration.Config""]
        Settings[""System.Lazy<Newtonsoft.Json.Linq.JObject> Settings""]
        ConfigFactory[""Config.ConfigFactory()""]
    end
    
    JSONConfig -->|Loaded via File.ReadAllText| ConfigFactory
    ConfigFactory -->|Initializes| Settings
    CommandLine -->|Parsed via ParseArguments| Parser
    Parser -->|Dictionary passed to| ConfigClass
    ConfigClass -->|MergeCommandLineArgumentsWithConfiguration| Settings
```
Sources: [Launcher/config.json:1-9](), [Configuration/Config.cs:31-86](), [Configuration/LeanArgumentParser.cs:24-37]()

## The Config Class

The `Config` class is a static utility that loads required external variables to launch the engine [Configuration/Config.cs:31-32](). It uses a `Lazy<JObject>` named `Settings` to ensure thread-safe, one-time initialization of the configuration data [Configuration/Config.cs:83-85]().

### Key Functions

*   **`Config.Get(string key, string defaultValue)`**: Retrieves a value by key. If the key is `"environment"`, it resolves the nested environment logic [Configuration/Config.cs:141-156]().
*   **`Config.Set(string key, dynamic value)`**: Updates a configuration value in memory, primarily used for testing or runtime overrides [Configuration/Config.cs:172-175]().
*   **`Config.MergeCommandLineArgumentsWithConfiguration(Dictionary<string, object> cliArguments)`**: Merges parsed CLI arguments into the existing `Settings` object using `JsonMergeSettings` [Configuration/Config.cs:57-71]().
*   **`Config.GetEnvironment()`**: Resolves the fully qualified environment name (e.g., `"backtesting"` or `"live.interactive"`) by traversing the nested `"environments"` JSON structure [Configuration/Config.cs:114-133]().

Sources: [Configuration/Config.cs:31-156]()

## config.json Structure and Layering

The `config.json` file is the primary configuration manifest. It supports a "layering" effect where top-level items are loaded first, followed by environment-specific overrides [Launcher/config.json:2-7]().

### Core Configuration Keys

| Key | Description | Example |
| :--- | :--- | :--- |
| `environment` | The active execution environment [Launcher/config.json:9]() | `"backtesting"` |
| `algorithm-type-name` | The class name of the algorithm [Launcher/config.json:12]() | `"BasicTemplateFrameworkAlgorithm"` |
| `algorithm-language` | Language of the algorithm (CSharp/Python) [Launcher/config.json:15]() | `"CSharp"` |
| `algorithm-location` | Path to the DLL or Python script [Launcher/config.json:18]() | `"QuantConnect.Algorithm.CSharp.dll"` |
| `data-folder` | Path to the historical data directory [Launcher/config.json:25]() | `"../../../Data/"` |

### Handler Configuration
LEAN uses the configuration system to perform dependency injection for its internal handlers. These are resolved via the `Composer` in `LeanEngineSystemHandlers.FromConfiguration` [Engine/LeanEngineSystemHandlers.cs:107-114]().

*   **`job-queue-handler`**: `IJobQueueHandler` implementation [Launcher/config.json:37]().
*   **`api-handler`**: `IApi` implementation [Launcher/config.json:38]().
*   **`messaging-handler`**: `IMessagingHandler` implementation [Launcher/config.json:36]().
*   **`log-handler`**: `ILogHandler` implementation [Launcher/config.json:35]().

Sources: [Launcher/config.json:1-45](), [Engine/LeanEngineSystemHandlers.cs:107-114]()

## Command-Line Argument Parsers

LEAN includes `LeanArgumentParser` to parse command-line options via `McMaster.Extensions.CommandLineUtils` [Configuration/LeanArgumentParser.cs:17-24](). Supported options map directly to keys in `config.json`, enabling runtime parameter injection without modifying the file.

When `Program.Main` starts, arguments are parsed and merged into the active configuration:

```csharp
if (args.Length > 0)
{
    Config.MergeCommandLineArgumentsWithConfiguration(LeanArgumentParser.ParseArguments(args));
}
```
[Launcher/Program.cs:55-58]()

Sources: [Configuration/LeanArgumentParser.cs:17-124](), [Launcher/Program.cs:55-58]()

## Runtime Parameter Injection and Handler Flow

Configuration values are injected into system handlers during the engine's initialization phase.

**Handler Injection Flow**
```mermaid
sequenceDiagram
    participant Program as QuantConnect.Lean.Launcher.Program
    participant Config as QuantConnect.Configuration.Config
    participant SystemHandlers as QuantConnect.Lean.Engine.LeanEngineSystemHandlers
    participant Composer as System.ComponentModel.Composition.Composer

    Program->>Config: MergeCommandLineArgumentsWithConfiguration(args)
    Program->>SystemHandlers: FromConfiguration(composer)
    SystemHandlers->>Config: Config.Get("job-queue-handler", ...)
    Config-->>SystemHandlers: Returns Handler Type String
    SystemHandlers->>Composer: GetExportedValueByTypeName<IJobQueueHandler>()
    Composer-->>SystemHandlers: Instantiated IJobQueueHandler
```
Sources: [Launcher/Program.cs:47-67](), [Engine/LeanEngineSystemHandlers.cs:107-114]()

### System Limits and Constraints

The configuration system also defines physical and operational limits for the engine:

*   **Symbol Limits**: `symbol-minute-limit`, `symbol-second-limit`, and `symbol-tick-limit` control data subscription density [Launcher/config.json:47-49]().
*   **Memory and Time**: The `Isolator` class uses execution limits to ensure the algorithm does not exceed memory caps (default 1024MB) or execution time limits [Common/Isolator.cs:28-58]().
*   **Chart Limits**: `maximum-data-points-per-chart-series` (default 1,000,000) and `maximum-chart-series` (default 30) [Launcher/config.json:70-73]().

Sources: [Launcher/config.json:47-73](), [Common/Isolator.cs:53-58]()

## Brokerage Specific Configuration

Each brokerage implementation requires specific keys in `config.json` for connectivity.

| Brokerage | Relevant Config Keys |
| :--- | :--- |
| **Interactive Brokers** | `ib-account`, `ib-user-name`, `ib-password`, `ib-host`, `ib-port` [Launcher/config.json:97-103]() |
| **Binance** | `binance-api-key`, `binance-api-secret`, `binance-api-url` [Launcher/config.json:145-149]() |
| **Coinbase** | `coinbase-api-key`, `coinbase-api-secret`, `coinbase-rest-api` [Launcher/config.json:136-139]() |

Sources: [Launcher/config.json:97-149]()

---

# Page: Extensions and Utilities

# Extensions and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/AddBetaIndicatorNewAssetsRegressionAlgorithm.cs](Algorithm.CSharp/AddBetaIndicatorNewAssetsRegressionAlgorithm.cs)
- [Algorithm.CSharp/AddBetaIndicatorRegressionAlgorithm.cs](Algorithm.CSharp/AddBetaIndicatorRegressionAlgorithm.cs)
- [Algorithm.CSharp/AutomaticIndicatorWarmupOptionIndicatorsMirrorContractsRegressionAlgorithm.cs](Algorithm.CSharp/AutomaticIndicatorWarmupOptionIndicatorsMirrorContractsRegressionAlgorithm.cs)
- [Algorithm.CSharp/CoinbaseCryptoYearMarketTradingRegressionAlgorithm.cs](Algorithm.CSharp/CoinbaseCryptoYearMarketTradingRegressionAlgorithm.cs)
- [Algorithm.CSharp/HSIFutureDailyRegressionAlgorithm.cs](Algorithm.CSharp/HSIFutureDailyRegressionAlgorithm.cs)
- [Algorithm.CSharp/HSIFutureHourRegressionAlgorithm.cs](Algorithm.CSharp/HSIFutureHourRegressionAlgorithm.cs)
- [Algorithm.CSharp/HistoryAlgorithm.cs](Algorithm.CSharp/HistoryAlgorithm.cs)
- [Algorithm.CSharp/NikkeiIndexRegressionAlgorithm.cs](Algorithm.CSharp/NikkeiIndexRegressionAlgorithm.cs)
- [Algorithm.CSharp/RegressionTests/CorrelationLastComputedValueRegressionAlgorithm.cs](Algorithm.CSharp/RegressionTests/CorrelationLastComputedValueRegressionAlgorithm.cs)
- [Algorithm/QCAlgorithm.History.cs](Algorithm/QCAlgorithm.History.cs)
- [Algorithm/QCAlgorithm.Python.cs](Algorithm/QCAlgorithm.Python.cs)
- [Common/Data/HistoryRequest.cs](Common/Data/HistoryRequest.cs)
- [Common/Data/HistoryRequestFactory.cs](Common/Data/HistoryRequestFactory.cs)
- [Common/Data/SliceExtensions.cs](Common/Data/SliceExtensions.cs)
- [Common/Exchange.cs](Common/Exchange.cs)
- [Common/Extensions.cs](Common/Extensions.cs)
- [Common/Global.cs](Common/Global.cs)
- [Common/Messages/Messages.Algorithm.cs](Common/Messages/Messages.Algorithm.cs)
- [Common/Properties/SharedAssemblyInfo.cs](Common/Properties/SharedAssemblyInfo.cs)
- [Common/Securities/UniverseManager.cs](Common/Securities/UniverseManager.cs)
- [Common/Time.cs](Common/Time.cs)
- [Common/Util/LinqExtensions.cs](Common/Util/LinqExtensions.cs)
- [Data/index/ose/minute/n225/20210114_trade.zip](Data/index/ose/minute/n225/20210114_trade.zip)
- [Indicators/Beta.cs](Indicators/Beta.cs)
- [Indicators/Correlation.cs](Indicators/Correlation.cs)
- [Indicators/Covariance.cs](Indicators/Covariance.cs)
- [Indicators/DualSymbolIndicator.cs](Indicators/DualSymbolIndicator.cs)
- [Indicators/MultiSymbolIndicator.cs](Indicators/MultiSymbolIndicator.cs)
- [Tests/Algorithm/AlgorithmAddDataTests.cs](Tests/Algorithm/AlgorithmAddDataTests.cs)
- [Tests/Algorithm/AlgorithmHistoryTests.cs](Tests/Algorithm/AlgorithmHistoryTests.cs)
- [Tests/Common/ExchangeTest.cs](Tests/Common/ExchangeTest.cs)
- [Tests/Common/TimeTests.cs](Tests/Common/TimeTests.cs)
- [Tests/Common/Util/ExtensionsTests.cs](Tests/Common/Util/ExtensionsTests.cs)
- [Tests/Indicators/AlphaIndicatorTests.cs](Tests/Indicators/AlphaIndicatorTests.cs)
- [Tests/Indicators/BetaIndicatorTests.cs](Tests/Indicators/BetaIndicatorTests.cs)
- [Tests/Indicators/CommonIndicatorTests.cs](Tests/Indicators/CommonIndicatorTests.cs)
- [Tests/Indicators/CorrelationPearsonTests.cs](Tests/Indicators/CorrelationPearsonTests.cs)
- [Tests/Indicators/CovarianceTests.cs](Tests/Indicators/CovarianceTests.cs)
- [Tests/TestData/spy_qqq_cov.csv](Tests/TestData/spy_qqq_cov.csv)

</details>



## Purpose and Scope

This page documents the auxiliary infrastructure and utility classes within LEAN, including `Extensions.cs`, `LinqExtensions.cs`, `Time.cs`, and `Global.cs`. These classes provide helper methods, collection operations, date/time manipulation routines, serialization helpers, global enums, and Python interoperability utilities via Python.NET (`Python.Runtime`).

For configuration parameters, see [Configuration System](#7.1). For logging and error management, see [Logging and Messaging](#7.3).

**Sources:** [Common/Extensions.cs:69-73](), [Common/Util/LinqExtensions.cs:25-29](), [Common/Time.cs:27-31](), [Common/Global.cs:26-29]()

---

## `Extensions.cs` Core Utility Methods

The `Extensions.cs` class contains hundreds of static extension methods designed to extend standard .NET types and LEAN domain classes. 

```mermaid
graph TB
    subgraph "Natural Language Space: Utility System Architecture"
        NS_Time["Time Zone Mapping"]
        NS_Python["Python Binding"]
        NS_Data["Data Serialization"]
    end

    subgraph "Code Entity Space: Implementation Classes"
        CE_Extensions["Extensions.cs<br/>(QuantConnect.Extensions)"]
        CE_Linq["LinqExtensions.cs<br/>(QuantConnect.Util.LinqExtensions)"]
        CE_Time["Time.cs<br/>(QuantConnect.Time)"]
        CE_Global["Global.cs<br/>(QuantConnect.DateFormat, Holding)"]
    end

    NS_Time --> CE_Extensions
    NS_Time --> CE_Time
    NS_Python --> CE_Extensions
    NS_Data --> CE_Extensions
    NS_Data --> CE_Linq

    CE_Extensions -->|Contains| Method_TryGetPropertyValue["TryGetPropertyValue()"]
    CE_Extensions -->|Contains| Method_GetFlags["GetFlags()"]
    CE_Extensions -->|Contains| Method_PrefixTime["PrefixWithAlgorithmTime()"]
```
*Figure 1: Bridge from utility concepts to code entities.*

Key utility methods in `Extensions.cs` include:
- **`PrefixWithAlgorithmTime(this string message, DateTime algorithmTime)`**: Formats log messages with the standard LEAN algorithm timestamp format (`DateFormat.UI`) [Common/Extensions.cs:90-93]().
- **`TryGetPropertyValue<T>(this JObject jObject, string name)`**: Safely extracts a typed property from a Newtonsoft `JObject` [Common/Extensions.cs:137-151]().
- **`GetFlags<T>(long value)`**: Parses bitmask flag enumerations (such as `TradeConditionFlags`) into an iterable collection of typed enums [Common/Extensions.cs:156-162](), [Tests/Common/Util/ExtensionsTests.cs:56-63]().

**Sources:** [Common/Extensions.cs:70-162](), [Tests/Common/Util/ExtensionsTests.cs:56-63]()

---

## LINQ and Collection Extensions (`LinqExtensions.cs`)

The `LinqExtensions.cs` class provides advanced LINQ operators tailored for high-performance financial data processing, batching, and collection manipulation.

```mermaid
graph LR
    subgraph "Natural Language Space: Collection Operations"
        NL_Batch["Batching Collections"]
        NL_ReadOnly["Immutable Dictionaries"]
        NL_Median["Statistical Median"]
    end

    subgraph "Code Entity Space: LinqExtensions Methods"
        CE_ToReadOnly["ToReadOnlyDictionary()"]
        CE_ToHashSet["ToHashSet()"]
        CE_Median["Median()"]
        CE_IsNullOrEmpty["IsNullOrEmpty()"]
    end

    NL_Batch --> CE_ToReadOnly
    NL_ReadOnly --> CE_ToReadOnly
    NL_Median --> CE_Median

    CE_ToReadOnly -->|Returns| IReadOnlyDict["IReadOnlyDictionary<K, V>"]
    CE_Median -->|Computes| MedianVal["T or TProperty"]
```
*Figure 2: Mapping collection utilities to LINQ extension methods.*

Key methods provided in `LinqExtensions.cs`:
- **`ToReadOnlyDictionary<K, V>(this IEnumerable<KeyValuePair<K, V>> enumerable)`**: Wraps a standard dictionary into an `IReadOnlyDictionary<K, V>` [Common/Util/LinqExtensions.cs:37-40]().
- **`ToHashSet<T, TResult>(this IEnumerable<T> enumerable, Func<T, TResult> selector)`**: Projects and collects items directly into a `HashSet<TResult>` [Common/Util/LinqExtensions.cs:50-53]().
- **`Median<T>(this IEnumerable<T> enumerable)`**: Computes the median value of a numerical or comparable collection [Common/Util/LinqExtensions.cs:111-115]().
- **`IsNullOrEmpty<T>(this IEnumerable<T> enumerable)`**: Safely checks whether a collection reference is null or empty [Common/Util/LinqExtensions.cs:100-103]().

**Sources:** [Common/Util/LinqExtensions.cs:28-115]()

---

## Time and Date Utilities (`Time.cs` & `Extensions.cs`)

LEAN manages multiple time zones and continuous time series via `Time.cs` and time-related extension methods in `Extensions.cs`.

### Time Constants and Date Formats
`Time.cs` defines standard time constants (`OneYear`, `OneDay`, `OneHour`, `OneMinute`, `OneSecond`) and absolute bounds like `Start` (`1998-01-02`) and `EndOfTime` (`2050-12-31`) [Common/Time.cs:54-99](). `DateFormat` in `Global.cs` provides standard formatting strings such as `DateFormat.UI` (`yyyy-MM-dd HH:mm:ss`) and `DateFormat.Json` (`yyyy-MM-ddTHH:mm:ss`) [Common/Global.cs:30-62]().

### Daylight Saving Time and Rounding
`Extensions` implements NodaTime zone local mapping resolvers (`_mappingResolver`) using `Resolvers.ReturnLater` and `Resolvers.ReturnStartOfIntervalAfter` to prevent infinite loops during `FillForwardEnumerator` executions across DST boundaries [Common/Extensions.cs:96-103](). 

**Sources:** [Common/Time.cs:27-100](), [Common/Global.cs:30-62](), [Common/Extensions.cs:96-103]()

---

## Global Enumerations and Shared Data Structures (`Global.cs`)

`Global.cs` houses engine-wide data structures and state representations, notably the `Holding` class, which encapsulates portfolio position details for backend and live trading nodes.

```mermaid
graph TD
    HoldingClass["Holding class<br/>(Common/Global.cs)"] --> SymbolProp["Symbol Symbol"]
    HoldingClass --> SecurityTypeProp["SecurityType Type"]
    HoldingClass --> CurrencySymbol["string CurrencySymbol"]
    HoldingClass --> AveragePrice["decimal AveragePrice"]
    HoldingClass --> Quantity["decimal Quantity"]
    HoldingClass --> MarketPrice["decimal MarketPrice"]
    HoldingClass --> MarketValue["decimal MarketValue"]
    HoldingClass --> UnrealizedPnL["decimal UnrealizedPnL"]
```
*Figure 3: Structure of the Holding class in Global.cs.*

The `Holding` class tracks symbol state, average purchase price, raw quantity, market price, currency symbols, and calculates smart-rounded unrealized profit/loss (`UnrealizedPnL`) [Common/Global.cs:67-182]().

**Sources:** [Common/Global.cs:26-182]()

---

## Python Interoperability Helpers (`Extensions.cs`, `QCAlgorithm.Python.cs`)

LEAN supports dual-language execution by exposing C# models to Python scripts via Python.NET (`Python.Runtime`).

### Method and Property Resolution
- **`GetMethod(this PyObject pyObject, string name)`**: Automatically checks for snake_case variants of C# methods to match Python naming conventions (e.g., mapping `OnData` to `on_data`) [Common/Extensions.cs:632-650]().
- **`GetPythonBoolProperty(this PyObject pyObject, string name)`**: Extracts boolean flags from Python-defined algorithm components safely [Common/Extensions.cs:666-675]().

### Memory and Reference Management
- **`GetAndDispose<T>(this PyObject pyObject)`**: Unboxes a `PyObject` into a native C# type `T` and immediately invokes `.Dispose()` on the Python handle to prevent memory leaks in the Python C-API state.

**Sources:** [Common/Extensions.cs:632-865](), [Algorithm/QCAlgorithm.Python.cs:40-55]()

---

## Data Serialization, Hashing, and File System Utilities

- **Serialization**: Protobuf serialization extensions handle high-throughput binary serialization for market data types (`Tick`, `TradeBar`, `QuoteBar`) [Common/Extensions.cs:336-403](). JSON deserialization helpers (`DeserializeList<T>()`) parse flexible JSON payloads from configuration or REST endpoints [Common/Extensions.cs:222-258](), [Tests/Common/Util/ExtensionsTests.cs:75-117]().
- **Hashing**: `GetHash()` generates deterministic MD5 cryptographic hashes for order dictionaries and regression test validations [Common/Extensions.cs:523-571]().
- **File System**: `IsDirectoryEmpty()` caches directory status checks using internal dictionary lookups, while `IsOutOfDate()` verifies local data freshness against the `downloader-data-update-period` configuration key [Common/Extensions.cs:74-184]().

**Sources:** [Common/Extensions.cs:74-403](), [Common/Extensions.cs:523-571](), [Tests/Common/Util/ExtensionsTests.cs:75-117]()

---

# Page: Logging and Messaging

# Logging and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Common/Interfaces/IMessagingHandler.cs](Common/Interfaces/IMessagingHandler.cs)
- [Common/Messages/Messages.Notifications.cs](Common/Messages/Messages.Notifications.cs)
- [Common/Messages/Messages.Optimizer.Objectives.cs](Common/Messages/Messages.Optimizer.Objectives.cs)
- [Common/Messages/Messages.Optimizer.Parameters.cs](Common/Messages/Messages.Optimizer.Parameters.cs)
- [Common/Messages/Messages.Python.cs](Common/Messages/Messages.Python.cs)
- [Common/Notifications/Notification.cs](Common/Notifications/Notification.cs)
- [Common/Notifications/NotificationJsonConverter.cs](Common/Notifications/NotificationJsonConverter.cs)
- [Common/Notifications/NotificationManager.cs](Common/Notifications/NotificationManager.cs)
- [Common/Optimizer/Objectives/ExtremumJsonConverter.cs](Common/Optimizer/Objectives/ExtremumJsonConverter.cs)
- [Common/Packets/AlgorithmStatusPacket.cs](Common/Packets/AlgorithmStatusPacket.cs)
- [Common/Util/JsonRoundingConverter.cs](Common/Util/JsonRoundingConverter.cs)
- [Common/Util/Validate.cs](Common/Util/Validate.cs)
- [Logging/CompositeLogHandler.cs](Logging/CompositeLogHandler.cs)
- [Logging/ConsoleErrorLogHandler.cs](Logging/ConsoleErrorLogHandler.cs)
- [Logging/ConsoleLogHandler.cs](Logging/ConsoleLogHandler.cs)
- [Logging/FileLogHandler.cs](Logging/FileLogHandler.cs)
- [Logging/FunctionalLogHandler.cs](Logging/FunctionalLogHandler.cs)
- [Logging/ILogHandler.cs](Logging/ILogHandler.cs)
- [Logging/ILogHandlerExtensions.cs](Logging/ILogHandlerExtensions.cs)
- [Logging/Log.cs](Logging/Log.cs)
- [Logging/LogEntry.cs](Logging/LogEntry.cs)
- [Logging/LogType.cs](Logging/LogType.cs)
- [Logging/QueueLogHandler.cs](Logging/QueueLogHandler.cs)
- [Logging/WhoCalledMe.cs](Logging/WhoCalledMe.cs)
- [Messaging/EventMessagingHandler.cs](Messaging/EventMessagingHandler.cs)
- [Messaging/Messaging.cs](Messaging/Messaging.cs)
- [Messaging/StreamingMessageHandler.cs](Messaging/StreamingMessageHandler.cs)
- [Tests/Common/Notifications/NotificationEmailTests.cs](Tests/Common/Notifications/NotificationEmailTests.cs)
- [Tests/Common/Notifications/NotificationFtpTests.cs](Tests/Common/Notifications/NotificationFtpTests.cs)
- [Tests/Common/Notifications/NotificationJsonConverterTests.cs](Tests/Common/Notifications/NotificationJsonConverterTests.cs)
- [Tests/Common/Notifications/NotificationManagerTests.cs](Tests/Common/Notifications/NotificationManagerTests.cs)
- [Tests/Common/Util/JsonRoundingConverterTests.cs](Tests/Common/Util/JsonRoundingConverterTests.cs)
- [Tests/Common/Util/ValidateTests.cs](Tests/Common/Util/ValidateTests.cs)
- [Tests/Common/Util/WhoCalledMeTests.cs](Tests/Common/Util/WhoCalledMeTests.cs)
- [Tests/Logging/FileLogHandlerTests.cs](Tests/Logging/FileLogHandlerTests.cs)
- [Tests/Messaging/StreamingMessageHandlerTests.cs](Tests/Messaging/StreamingMessageHandlerTests.cs)

</details>



## Purpose and Scope

This document details LEAN's logging and messaging infrastructure, which provides diagnostic output, structured logging, and external notification pipelines throughout the trading engine lifecycle. The logging subsystem (`ILogHandler`) captures debug information, errors, and trace statements from core engine components, while the messaging subsystem (`IMessagingHandler`) handles cross-process communication, packet serialization over ZeroMQ, and live trading notifications (email, SMS, webhooks, Telegram, FTP).

For related documentation, see [Result Handling](#3.3) for statistics generation and [Configuration System](#7.1) for configuring log paths and network ports.

---

## Logging Architecture

LEAN separates log generation from transport and persistence using a pluggable architecture. The static facade class `Log` delegates all logging operations to a global `ILogHandler` implementation [Logging/Log.cs:28-44]().

### Log Handler Interface and Implementations

The `ILogHandler` interface defines the core contract for writing log messages across different severity levels [Logging/ILogHandler.cs:25-51]().

```mermaid
graph TB
    subgraph "Logging Code Entity Space"
        LogClass["Log<br/>Logging/Log.cs"]
        ILogHandler["ILogHandler<br/>Logging/ILogHandler.cs"]
        ConsoleHandler["ConsoleLogHandler<br/>Logging/ConsoleLogHandler.cs"]
        FileHandler["FileLogHandler<br/>Logging/FileLogHandler.cs"]
        QueueHandler["QueueLogHandler<br/>Logging/QueueLogHandler.cs"]
        CompositeHandler["CompositeLogHandler<br/>Logging/CompositeLogHandler.cs"]
    end
    
    LogClass -->|"Delegates to"| ILogHandler
    ILogHandler --> ConsoleHandler
    ILogHandler --> FileHandler
    ILogHandler --> QueueHandler
    ILogHandler --> CompositeHandler
```
**Diagram: Logging System Code Entity Relationship**  
Sources: [Logging/Log.cs:28-44](), [Logging/ILogHandler.cs:25-51](), [Logging/ConsoleLogHandler.cs:25-26](), [Logging/FileLogHandler.cs:25-26]()

The interface methods include:
- `Error(string text)`: Records error conditions [Logging/ILogHandler.cs:31]().
- `Debug(string text)`: Records development or debug text [Logging/ILogHandler.cs:37]().
- `Trace(string text)`: Records diagnostic trace output [Logging/ILogHandler.cs:43]().
- `Report(string text)`: Records performance or evaluation report metrics [Logging/ILogHandler.cs:49]().

### Built-in Log Handlers

- **`ConsoleLogHandler`**: Writes timestamped messages to `Console.Out` and `Console.Error` using `DefaultDateFormat` (`yyyyMMdd HH:mm:ss.fff`) [Logging/ConsoleLogHandler.cs:27-66](). In debug configurations, error messages are highlighted using `Console.ForegroundColor = ConsoleColor.Red` [Logging/ConsoleLogHandler.cs:59-65]().
- **`FileLogHandler`**: Appends log records to disk (`log.txt` by default) via a `Lazy<TextWriter>` wrapper around `File.Open` with `FileMode.Append` and `FileShare.Read` [Logging/FileLogHandler.cs:40-46](). It provides thread synchronization across concurrent logging threads using an internal `_lock` object [Logging/FileLogHandler.cs:29-30, 129-134]().
- **`QueueLogHandler`**: Buffers log messages in an in-memory queue for asynchronous flushing.
- **`CompositeLogHandler`**: Broadcasts log entries to multiple underlying `ILogHandler` instances simultaneously.

Sources: [Logging/ConsoleLogHandler.cs:25-103](), [Logging/FileLogHandler.cs:25-137](), [Logging/Log.cs:28-163]()

---

## Messaging Architecture

The messaging system manages bidirectional data packets and notification dispatching between the LEAN engine and external interfaces or UI layers [Common/Interfaces/IMessagingHandler.cs:25-60]().

### Messaging Handler Interface

```mermaid
graph TB
    subgraph "Messaging Code Entity Space"
        IMessagingHandler["IMessagingHandler<br/>Common/Interfaces/IMessagingHandler.cs"]
        Messaging["Messaging<br/>Messaging/Messaging.cs"]
        StreamingMessageHandler["StreamingMessageHandler<br/>Messaging/StreamingMessageHandler.cs"]
        EventMessagingHandler["EventMessagingHandler<br/>Messaging/EventMessagingHandler.cs"]
    end
    
    IMessagingHandler --> Messaging
    IMessagingHandler --> StreamingMessageHandler
    IMessagingHandler --> EventMessagingHandler
```
**Diagram: Messaging Handler Implementations**  
Sources: [Common/Interfaces/IMessagingHandler.cs:28-60](), [Messaging/Messaging.cs:29-30](), [Messaging/StreamingMessageHandler.cs:34-34](), [Messaging/EventMessagingHandler.cs:27-27]()

The `IMessagingHandler` contract exposes:
- `HasSubscribers`: Boolean property indicating active message listeners [Common/Interfaces/IMessagingHandler.cs:35]().
- `Initialize(MessagingHandlerInitializeParameters parameters)`: Initializes transport channels [Common/Interfaces/IMessagingHandler.cs:41]().
- `SetAuthentication(AlgorithmNodePacket job)`: Sets up user authentication and job context [Common/Interfaces/IMessagingHandler.cs:47]().
- `Send(Packet packet)`: Transmits a base `Packet` object [Common/Interfaces/IMessagingHandler.cs:53]().
- `SendNotification(Notification notification)`: Dispatches user-level notifications [Common/Interfaces/IMessagingHandler.cs:59]().

### Concrete Messaging Implementations

1. **`Messaging` (Local Desktop)**: Ignores `HasSubscribers` and unconditionally routes `PacketType` values (e.g., `Debug`, `Log`, `RuntimeError`, `BacktestResult`) to `Log.Trace()` or `Log.Error()` [Messaging/Messaging.cs:32-108](). When receiving a completed `BacktestResultPacket` (`Progress == 1`), it computes an order list hash and formats statistics for tracing [Messaging/Messaging.cs:94-106]().
2. **`StreamingMessageHandler`**: Utilizes NetMQ `PushSocket` over TCP to stream serialized JSON packets [Messaging/StreamingMessageHandler.cs:34-108](). The port is resolved from the `desktop-http-port` configuration key [Messaging/StreamingMessageHandler.cs:54]().
3. **`EventMessagingHandler`**: Exposes C# events (`DebugEvent`, `LogEvent`, `RuntimeErrorEvent`, `BacktestResultEvent`) for intra-process UI integration [Messaging/EventMessagingHandler.cs:72-94](). It buffers packets in a `Queue<Packet>` until `LoadingComplete()` is invoked [Messaging/EventMessagingHandler.cs:31, 57-60, 101-106]().

Sources: [Common/Interfaces/IMessagingHandler.cs:29-60](), [Messaging/Messaging.cs:29-130](), [Messaging/StreamingMessageHandler.cs:34-140](), [Messaging/EventMessagingHandler.cs:27-199]()

---

## Notification System

The `NotificationManager` class coordinates user notifications generated during live trading algorithms [Common/Notifications/NotificationManager.cs:25-41]().

### Notification Data Flow

```mermaid
sequenceDiagram
    participant QC as QCAlgorithm / User Code
    participant NM as NotificationManager
    participant Notif as Notification (Abstract)
    participant IMH as IMessagingHandler
    
    QC->>NM: Email / Sms / Web / Telegram / Ftp(...)
    NM->>Notif: Instantiate NotificationEmail/Sms/etc.
    NM->>NM: Messages.Enqueue(notification)
    Note over NM,IMH: Engine drains queue during live execution
    IMH->>Notif: SendNotification(notification)
    Notif->>Notif: Send() execution
```
**Diagram: Notification Queuing and Dispatch Flow**  
Sources: [Common/Notifications/NotificationManager.cs:51-171](), [Common/Notifications/Notification.cs:29-39]()

### Notification Types
All notifications inherit from the abstract `Notification` base class decorated with `NotificationJsonConverter` [Common/Notifications/Notification.cs:28-30]():
- **`NotificationEmail`**: Validates destination addresses using `Validate.EmailAddress` and stores subject, message body, data attachments, and headers [Common/Notifications/Notification.cs:108-160]().
- **`NotificationSms`**: Encapsulates phone numbers and text messages (limited to 160 characters) [Common/Notifications/Notification.cs:80-103]().
- **`NotificationWeb`**: Executes REST POST requests to target web addresses with optional JSON-serialized payloads and headers [Common/Notifications/Notification.cs:44-75]().
- **`NotificationTelegram`**: Targets chat IDs or group IDs using custom or default bot tokens [Common/Notifications/Notification.cs:165-193]().
- **`NotificationFtp`**: Uploads file payloads to remote FTP or SFTP servers [Common/Notifications/NotificationManager.cs:155-171]().

Sources: [Common/Notifications/Notification.cs:29-193](), [Common/Notifications/NotificationManager.cs:25-166](), [Tests/Common/Notifications/NotificationManagerTests.cs:43-107]()

---

## Performance and Flood Protection

To prevent runaway loops from exhausting disk space or flooding downstream messaging queues, the `Log` class implements duplicate message suppression [Logging/Log.cs:102-109, 147-151](). Consecutive identical calls to `Log.Trace()` or `Log.Error()` are suppressed unless `overrideMessageFloodProtection` is explicitly set to `true` [Logging/Log.cs:103, 145]().

Sources: [Logging/Log.cs:28-163]()

Sources: [Logging/Log.cs:28-163](), [Logging/ILogHandler.cs:25-51](), [Logging/ConsoleLogHandler.cs:25-103](), [Logging/FileLogHandler.cs:25-137](), [Common/Interfaces/IMessagingHandler.cs:29-60](), [Messaging/Messaging.cs:29-130](), [Messaging/StreamingMessageHandler.cs:34-140](), [Messaging/EventMessagingHandler.cs:27-199](), [Common/Notifications/Notification.cs:29-193](), [Common/Notifications/NotificationManager.cs:25-166]()

---

# Page: Optimizer System

# Optimizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/IsMarketOpenCheckAlgorithm.cs](Algorithm.CSharp/IsMarketOpenCheckAlgorithm.cs)
- [Algorithm.CSharp/IsMarketOpenCheckWithExtendedMarketHoursAlgorithm.cs](Algorithm.CSharp/IsMarketOpenCheckWithExtendedMarketHoursAlgorithm.cs)
- [Algorithm.CSharp/StatisticsResultsAlgorithm.cs](Algorithm.CSharp/StatisticsResultsAlgorithm.cs)
- [Algorithm.Python/StatisticsResultsAlgorithm.py](Algorithm.Python/StatisticsResultsAlgorithm.py)
- [Algorithm/QCAlgorithm.Plotting.cs](Algorithm/QCAlgorithm.Plotting.cs)
- [Common/Api/BaseOptimization.cs](Common/Api/BaseOptimization.cs)
- [Common/Api/Optimization.cs](Common/Api/Optimization.cs)
- [Common/Api/OptimizationBacktest.cs](Common/Api/OptimizationBacktest.cs)
- [Common/Api/OptimizationBacktestJsonConverter.cs](Common/Api/OptimizationBacktestJsonConverter.cs)
- [Common/Optimizer/Objectives/Constraint.cs](Common/Optimizer/Objectives/Constraint.cs)
- [Common/Optimizer/Objectives/Objective.cs](Common/Optimizer/Objectives/Objective.cs)
- [Common/Optimizer/Objectives/Target.cs](Common/Optimizer/Objectives/Target.cs)
- [Common/Optimizer/Parameters/OptimizationParameter.cs](Common/Optimizer/Parameters/OptimizationParameter.cs)
- [Common/Optimizer/Parameters/OptimizationStepParameter.cs](Common/Optimizer/Parameters/OptimizationStepParameter.cs)
- [Configuration/ApplicationParser.cs](Configuration/ApplicationParser.cs)
- [Configuration/CommandLineOption.cs](Configuration/CommandLineOption.cs)
- [Configuration/LeanArgumentParser.cs](Configuration/LeanArgumentParser.cs)
- [Configuration/OptimizerArgumentParser.cs](Configuration/OptimizerArgumentParser.cs)
- [Indicators/RelativeMovingAverage.cs](Indicators/RelativeMovingAverage.cs)
- [Optimizer.Launcher/ConsoleLeanOptimizer.cs](Optimizer.Launcher/ConsoleLeanOptimizer.cs)
- [Optimizer.Launcher/Program.cs](Optimizer.Launcher/Program.cs)
- [Optimizer.Launcher/Properties/AssemblyInfo.cs](Optimizer.Launcher/Properties/AssemblyInfo.cs)
- [Optimizer/LeanOptimizer.cs](Optimizer/LeanOptimizer.cs)
- [Optimizer/OptimizationNodePacket.cs](Optimizer/OptimizationNodePacket.cs)
- [Optimizer/Properties/AssemblyInfo.cs](Optimizer/Properties/AssemblyInfo.cs)
- [Optimizer/Strategies/EulerSearchOptimizationStrategy.cs](Optimizer/Strategies/EulerSearchOptimizationStrategy.cs)
- [Optimizer/Strategies/OptimizationStrategySettings.cs](Optimizer/Strategies/OptimizationStrategySettings.cs)
- [Optimizer/Strategies/StepBaseOptimizationStrategy.cs](Optimizer/Strategies/StepBaseOptimizationStrategy.cs)
- [Tests/Algorithm/AlgorithmPlottingTests.cs](Tests/Algorithm/AlgorithmPlottingTests.cs)
- [Tests/Api/OptimizationBacktestJsonConverterTests.cs](Tests/Api/OptimizationBacktestJsonConverterTests.cs)
- [Tests/Api/OptimizationTests.cs](Tests/Api/OptimizationTests.cs)
- [Tests/Configuration/ApplicationParserTests.cs](Tests/Configuration/ApplicationParserTests.cs)
- [Tests/Indicators/RelativeMovingAverageTests.cs](Tests/Indicators/RelativeMovingAverageTests.cs)
- [Tests/Optimizer/ConsoleLeanOptimizerTests.cs](Tests/Optimizer/ConsoleLeanOptimizerTests.cs)
- [Tests/Optimizer/FakeLeanOptimizer.cs](Tests/Optimizer/FakeLeanOptimizer.cs)
- [Tests/Optimizer/Objectives/ConstraintTests.cs](Tests/Optimizer/Objectives/ConstraintTests.cs)
- [Tests/Optimizer/Objectives/TargetTests.cs](Tests/Optimizer/Objectives/TargetTests.cs)
- [Tests/Optimizer/OptimizationNodePacketTests.cs](Tests/Optimizer/OptimizationNodePacketTests.cs)
- [Tests/Optimizer/Strategies/EulerSearchOptimizationStrategyTests.cs](Tests/Optimizer/Strategies/EulerSearchOptimizationStrategyTests.cs)
- [Tests/Optimizer/Strategies/OptimizationStrategyTests.cs](Tests/Optimizer/Strategies/OptimizationStrategyTests.cs)
- [Tests/TestData/spy_with_rma.csv](Tests/TestData/spy_with_rma.csv)

</details>



The LEAN Optimizer System is a high-performance parameter optimization framework designed to execute multiple backtests across a defined parameter space. It automates the process of finding optimal algorithm parameters by orchestrating the execution of `Lean.Engine` or local process instances and evaluating their results against specific objectives and constraints.

Sources: [Optimizer/LeanOptimizer.cs:31-35]()

## Architecture and Core Classes

The optimization process is managed by a central engine that interfaces with optimization strategies to determine the next set of parameters to test based on the results of completed backtests.

### Optimizer Launcher
The `Optimizer.Launcher` project serves as the entry point (`Program.Main`) for running optimizations [Optimizer.Launcher/Program.cs:33-34](). It parses command-line arguments using `OptimizerArgumentParser` [Optimizer.Launcher/Program.cs:36-39](), merges them into the configuration system, configures logging handlers, deserializes the optimization packet (`OptimizationNodePacket`), and instantiates the chosen optimizer implementation [Optimizer.Launcher/Program.cs:45-75]().

Sources: [Optimizer.Launcher/Program.cs:33-104]()

### LeanOptimizer Base Class
`LeanOptimizer` is an abstract base class responsible for managing the lifecycle of an optimization job [Optimizer/LeanOptimizer.cs:31-35](). It maintains collections for running and pending parameter sets (`RunningParameterSetForBacktest`, `PendingParameterSet`) [Optimizer/LeanOptimizer.cs:71-77](), holds the selected `IOptimizationStrategy` [Optimizer/LeanOptimizer.cs:82](), and monitors the optimization target criterion [Optimizer/LeanOptimizer.cs:66](). When the strategy yields a new parameter set via its `NewParameterSet` event, `LeanOptimizer` triggers the execution of a new backtest [Optimizer/LeanOptimizer.cs:130-139]().

Sources: [Optimizer/LeanOptimizer.cs:31-140]()

### ConsoleLeanOptimizer
`ConsoleLeanOptimizer` inherits from `LeanOptimizer` and implements local process-based backtest execution [Optimizer.Launcher/ConsoleLeanOptimizer.cs:30-31](). It spins up independent Lean runner processes for each parameter set, allocating a dedicated result subdirectory (`opt-{OptimizationId}/{backtestId}`) to prevent log collisions [Optimizer.Launcher/ConsoleLeanOptimizer.cs:45-89](). Upon process exit, it reads the resulting JSON statistics and feeds them back into the optimization workflow [Optimizer.Launcher/ConsoleLeanOptimizer.cs:97-110]().

Sources: [Optimizer.Launcher/ConsoleLeanOptimizer.cs:30-115]()

### Optimization Execution Flow
The following diagram illustrates the structural flow from launcher initialization down to process execution and objective evaluation, mapping natural language system concepts to code entities.

**Optimization Execution Flow**
```mermaid
graph TD
    "LauncherProgram" ["Program.Main"] -->|"Merges Config & Instantiates"| "LeanOptimizerBase" ["LeanOptimizer"]
    "LeanOptimizerBase" -->|"Selects Strategy"| "OptStrategy" ["IOptimizationStrategy"]
    "OptStrategy" -->|"Fires NewParameterSet"| "LeanOptimizerBase"
    "LeanOptimizerBase" -->|"Launches Process"| "ConsoleOptimizer" ["ConsoleLeanOptimizer"]
    "ConsoleOptimizer" -->|"Executes via ProcessStartInfo"| "LeanEngine" ["QuantConnect.Lean.Launcher"]
    "LeanEngine" -->|"Generates JSON Result"| "ConsoleOptimizer"
    "ConsoleOptimizer" -->|"Invokes NewResult"| "LeanOptimizerBase"
    "LeanOptimizerBase" -->|"Evaluates Constraints & Target"| "OptObjective" ["Constraint / Target"]
```
Sources: [Optimizer.Launcher/Program.cs:33-104](), [Optimizer/LeanOptimizer.cs:103-140](), [Optimizer.Launcher/ConsoleLeanOptimizer.cs:80-115]()

## Optimization Strategies and Parameter Sets

Strategies define how the parameter space is explored. LEAN supports modular optimization strategies implementing `IOptimizationStrategy`.

| Strategy Class | Description |
| :--- | :--- |
| `GridSearchOptimizationStrategy` | Exhaustively searches every possible combination of parameters defined in the optimization space. |
| `EulerSearchOptimizationStrategy` | A heuristic search algorithm designed to find local optima more efficiently than a brute-force grid search. |

### Optimization Parameters
Parameters are defined inside the `OptimizationNodePacket` using subclasses of `OptimizationParameter`, such as `OptimizationStepParameter`, which defines a numeric range with explicit start, stop, and step intervals.

Sources: [Optimizer/OptimizationNodePacket.cs:92-95](), [Common/Optimizer/Parameters/OptimizationStepParameter.cs:1-35]()

Sources: [Optimizer.Launcher/Program.cs:49-65]()

## Objectives and Constraints

The optimizer evaluates each completed backtest using an objective `Target` and a collection of `Constraint` objects.

### Target (Objective)
The optimization `Target` specifies the metric to maximize or minimize (e.g., `Statistics.TotalProfit`, `SharpeRatio`) along with the extremum direction (`max` or `min`) [Optimizer.Launcher/Program.cs:60]().

### Constraints
`Constraint` inherits from `Objective` and allows the optimizer to filter out backtest runs that fail to satisfy specified statistical limits (e.g., maximum drawdown thresholds) [Common/Optimizer/Objectives/Constraint.cs:25-30](). 

The `Constraint.IsMet()` function parses the JSON backtest result, extracts the target token value, and compares it using specified `ComparisonOperatorTypes` [Common/Optimizer/Objectives/Constraint.cs:61-77]().

Sources: [Common/Optimizer/Objectives/Constraint.cs:25-86](), [Optimizer.Launcher/Program.cs:60-61]()

## Code Entity Mapping

The following diagram maps high-level optimizer abstractions to their concrete C# class implementations within the codebase.

**Natural Language to Code Entity Map**
```mermaid
classDiagram
    class "Optimization Job Packet" {
        +OptimizationNodePacket
        +Criterion: Target
        +Constraints: IReadOnlyList~Constraint~
        +OptimizationParameters: HashSet~OptimizationParameter~
    }
    class "Search Strategies" {
        +IOptimizationStrategy
        +GridSearchOptimizationStrategy
        +EulerSearchOptimizationStrategy
    }
    class "Objectives & Evaluation" {
        +Objective
        +Target
        +Constraint
        +IsMet(string jsonBacktestResult)
    }
    class "Engine Orchestration" {
        +LeanOptimizer
        +ConsoleLeanOptimizer
        +RunLean(ParameterSet, string)
    }

    OptimizationNodePacket --> IOptimizationStrategy : "Configures Strategy via Type"
    OptimizationNodePacket --> Target : "Defines Criterion"
    OptimizationNodePacket --> Constraint : "Contains List"
    LeanOptimizer --> OptimizationNodePacket : "Initialized with"
    LeanOptimizer --> IOptimizationStrategy : "Drives Strategy"
    Constraint --> Target : "Inherits/Extends"
    ConsoleLeanOptimizer --> LeanOptimizer : "Inherits"
```
Sources: [Optimizer/OptimizationNodePacket.cs:30-112](), [Optimizer/LeanOptimizer.cs:34-140](), [Optimizer.Launcher/ConsoleLeanOptimizer.cs:30-115](), [Common/Optimizer/Objectives/Constraint.cs:25-87]()

## Integration with LEAN Engine

The `LeanOptimizer` coordinates parallel executions by launching distinct Lean instances and monitoring their result artifacts.

1. **Packet Deserialization**: `Optimizer.Launcher` parses settings and configures an `OptimizationNodePacket` with constraints, parameters, and criteria [Optimizer.Launcher/Program.cs:53-65]().
2. **Process Isolation**: `ConsoleLeanOptimizer` isolates each backtest run by spawning separate `dotnet` processes with distinct `--results-destination-folder` arguments and parameter injections [Optimizer.Launcher/ConsoleLeanOptimizer.cs:80-112]().
3. **Result Lightweight Parsing**: Completed backtest JSON files are parsed into lightweight metrics via `OptimizationBacktestJsonConverter` to conserve memory across large optimization sweeps [Common/Api/OptimizationBacktestJsonConverter.cs:28-32]().

Sources: [Optimizer.Launcher/Program.cs:53-65](), [Optimizer.Launcher/ConsoleLeanOptimizer.cs:80-112](), [Common/Api/OptimizationBacktestJsonConverter.cs:28-80]()

---

# Page: ToolBox and Data Downloader

# ToolBox and Data Downloader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configuration/ToolboxArgumentParser.cs](Configuration/ToolboxArgumentParser.cs)
- [Tests/Engine/DataFeeds/ZipEntryNameSubscriptionFactoryTests.cs](Tests/Engine/DataFeeds/ZipEntryNameSubscriptionFactoryTests.cs)
- [Tests/ToolBox/CoarseUniverseGeneratorProgramTests.cs](Tests/ToolBox/CoarseUniverseGeneratorProgramTests.cs)
- [Tests/ToolBox/LeanDataReaderTests.cs](Tests/ToolBox/LeanDataReaderTests.cs)
- [Tests/ToolBox/RandomDataGenerator/OptionSymbolGeneratorTests.cs](Tests/ToolBox/RandomDataGenerator/OptionSymbolGeneratorTests.cs)
- [Tests/ToolBox/RandomDataGenerator/TickGeneratorTests.cs](Tests/ToolBox/RandomDataGenerator/TickGeneratorTests.cs)
- [Tests/ToolBox/ToolBoxTests.cs](Tests/ToolBox/ToolBoxTests.cs)
- [ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesConverter.cs](ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesConverter.cs)
- [ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesProcessor.cs](ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesProcessor.cs)
- [ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesReader.cs](ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesReader.cs)
- [ToolBox/CoarseUniverseGenerator/CoarseUniverseGeneratorProgram.cs](ToolBox/CoarseUniverseGenerator/CoarseUniverseGeneratorProgram.cs)
- [ToolBox/CoarseUniverseGenerator/SecurityIdentifierContext.cs](ToolBox/CoarseUniverseGenerator/SecurityIdentifierContext.cs)
- [ToolBox/LeanDataReader.cs](ToolBox/LeanDataReader.cs)
- [ToolBox/Program.cs](ToolBox/Program.cs)
- [ToolBox/QuantConnect.ToolBox.csproj](ToolBox/QuantConnect.ToolBox.csproj)
- [ToolBox/README.md](ToolBox/README.md)
- [ToolBox/RandomDataGenerator/DividendSplitMapGenerator.cs](ToolBox/RandomDataGenerator/DividendSplitMapGenerator.cs)
- [ToolBox/RandomDataGenerator/OptionSymbolGenerator.cs](ToolBox/RandomDataGenerator/OptionSymbolGenerator.cs)
- [ToolBox/RandomDataGenerator/RandomDataGeneratorProgram.cs](ToolBox/RandomDataGenerator/RandomDataGeneratorProgram.cs)
- [ToolBox/RandomDataGenerator/RandomDataGeneratorSettings.cs](ToolBox/RandomDataGenerator/RandomDataGeneratorSettings.cs)
- [ToolBox/RandomDataGenerator/TickGenerator.cs](ToolBox/RandomDataGenerator/TickGenerator.cs)

</details>



## Purpose and Scope

The ToolBox is a command-line interface (CLI) utility suite within LEAN, defined in the `QuantConnect.ToolBox` project (`[ToolBox/QuantConnect.ToolBox.csproj:1-16]()`). It provides comprehensive tools for downloading historical market data from various brokerages, converting raw data formats (such as AlgoSeek and Kaiko) into the LEAN-compatible format, generating synthetic data for testing environments, and reading/writing LEAN data files directly via `LeanDataReader` and `LeanDataWriter`.

**Sources:** [ToolBox/QuantConnect.ToolBox.csproj:1-16](), [ToolBox/Program.cs:29-31](), [ToolBox/README.md:12-16]()

---

## ToolBox CLI Architecture

The ToolBox entry point is `Program.Main`, which initializes logging, parses command-line options using `ToolboxArgumentParser`, and routes execution to the appropriate tool based on the `--app` parameter (`[ToolBox/Program.cs:31-125]()`).

```mermaid
---
title: "ToolBox CLI Execution Routing"
---
graph TD
    Main["Program.Main()"] --> Parser["ToolboxArgumentParser.ParseArguments()"]
    Parser --> AppSwitch{"targetApp"}
    
    subgraph "Converters"
        ASFC["AlgoSeekFuturesProgram.AlgoSeekFuturesConverter()"]
        KDC["KaikoDataConverterProgram.KaikoDataConverter()"]
    end
    
    subgraph "Generators"
        RDG["RandomDataGeneratorProgram.RandomDataGenerator()"]
        CUG["CoarseUniverseGeneratorProgram.CoarseUniverseGenerator()"]
    end

    AppSwitch -->|asfc| ASFC
    AppSwitch -->|kdc| KDC
    AppSwitch -->|rdg| RDG
    AppSwitch -->|cug| CUG
```
**Sources:** [ToolBox/Program.cs:31-125](), [Configuration/ToolboxArgumentParser.cs:27-70]()

### Argument Parsing
The `ToolboxArgumentParser` processes CLI options (`[Configuration/ToolboxArgumentParser.cs:27-70]()`), validating required parameters such as `--app`, `--tickers`, `--resolution`, and `--from-date`, alongside tool-specific configurations like `--quote-trade-ratio` or `--symbol-count`.

**Sources:** [Configuration/ToolboxArgumentParser.cs:27-70](), [ToolBox/Program.cs:42-58]()

---

## Data Converters

### AlgoSeek Futures Converter
The `AlgoSeekFuturesConverter` processes raw `.bz2` or `.gz` files from AlgoSeek into LEAN's multi-resolution format (Tick, Second, Minute, Hour, Daily) (`[ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesConverter.cs:34-65]()`).

1. **File Extraction**: Remote raw files are copied to a local temporary directory and extracted using `Compression.Extract7ZipArchive` (`[ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesConverter.cs:67-107]`).
2. **Reading**: The `AlgoSeekFuturesReader` implements `IEnumerator<Tick>` to read line-by-line from the extracted CSV files, handling column mapping and parsing timestamps (`[ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesReader.cs:33-101]()`).
3. **Processing**: The `AlgoSeekFuturesProcessor` aggregates ticks into bars (Trade, Quote, or Open Interest) using data consolidators (`[ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesProcessor.cs:31-182]()`).

```mermaid
---
title: "Data Conversion and Reading Pipeline"
---
graph LR
    RawFiles["AlgoSeek Raw Files"] --> Reader["AlgoSeekFuturesReader"]
    Reader --> Processor["AlgoSeekFuturesProcessor"]
    Processor --> Writer["LeanDataWriter"]
    Writer --> ZipStorage["Zipped Lean Data"]
    ZipStorage --> DataReader["LeanDataReader"]
    DataReader --> ParsedData["IEnumerable<BaseData>"]
```
**Sources:** [ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesConverter.cs:34-107](), [ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesReader.cs:33-101](), [ToolBox/AlgoSeekFuturesConverter/AlgoSeekFuturesProcessor.cs:31-182](), [ToolBox/LeanDataReader.cs:33-109]()

### Coarse Universe Generator
The `CoarseUniverseGeneratorProgram` constructs the fundamental `coarse` universe files required for equity universe selection (`[ToolBox/CoarseUniverseGenerator/CoarseUniverseGeneratorProgram.cs:41-73]()`). It iterates through daily equity data files, computing closing prices, trading volumes, dollar volumes, and fine fundamental availability flags (`[ToolBox/CoarseUniverseGenerator/CoarseUniverseGeneratorProgram.cs:110-150]()`).

**Sources:** [ToolBox/CoarseUniverseGenerator/CoarseUniverseGeneratorProgram.cs:41-73](), [ToolBox/CoarseUniverseGenerator/CoarseUniverseGeneratorProgram.cs:110-150]()

---

## Random Data Generator

The `RandomDataGeneratorProgram` orchestrates synthetic data creation via `RandomDataGenerator` and `RandomDataGeneratorSettings` (`[ToolBox/RandomDataGenerator/RandomDataGeneratorProgram.cs:34-58]`, `[ToolBox/RandomDataGenerator/RandomDataGeneratorSettings.cs:27-149]()`).

* **Settings Validation**: Parses configuration arguments such as `--start`, `--end`, `--symbol-count`, and security type defaults (`[ToolBox/RandomDataGenerator/RandomDataGeneratorSettings.cs:53-149]()`).
* **Security Initialization**: Sets up a `SecurityManager` and `SecurityService` equipped with volatility models and option pricing engines (`[ToolBox/RandomDataGenerator/RandomDataGeneratorProgram.cs:88-114]()`).
* **Execution**: Generates synthetic price walks, corporate actions (splits, dividends, renames), and option chains, optionally triggering `CoarseUniverseGeneratorProgram.CoarseUniverseGenerator()` upon completion (`[ToolBox/RandomDataGenerator/RandomDataGeneratorProgram.cs:116-125]()`).

**Sources:** [ToolBox/RandomDataGenerator/RandomDataGeneratorProgram.cs:34-133](), [ToolBox/RandomDataGenerator/RandomDataGeneratorSettings.cs:27-149]()

---

## Data Readers and Writers

### LeanDataReader
The `LeanDataReader` reads data directly from disk archives without injecting it into LEAN's live data feed enumeration stack (`[ToolBox/LeanDataReader.cs:33-109]()`). It parses zip paths, extracts zip entry streams using `SubscriptionDataConfig`, and yields `BaseData` instances (`[ToolBox/LeanDataReader.cs:110-148]()`). It is validated via dedicated unit tests (`[Tests/ToolBox/LeanDataReaderTests.cs:40-49]()`).

**Sources:** [ToolBox/LeanDataReader.cs:33-148](), [Tests/ToolBox/LeanDataReaderTests.cs:40-49]()

### LeanDataWriter and Storage
LEAN persists data into compressed `.zip` archives. The `Compression` utility class manages archive creation and entry extraction (`[Compression/Compression.cs:39-60]()`), while `ZipDataCacheProvider` optimizes frequent file access operations.

```mermaid
sequenceDiagram
    participant LDW as LeanDataWriter
    participant Comp as Compression
    participant Disk as Local Disk
    
    LDW->>LDW: Aggregate Data Points
    LDW->>Comp: ZipCreateAppendData(path, entry, data)
    Comp->>Disk: Write .zip file
    Note right of Disk: Data stored in<br/>Data/security/market/...
```
**Sources:** [Common/Data/LeanDataWriter.cs:26-35](), [Engine/DataFeeds/ZipDataCacheProvider.cs:34-51]()

---

## DownloaderDataProvider

The `DownloaderDataProvider` bridges LEAN's `IDataProvider` abstraction with external brokerage `IDataDownloader` implementations (such as Interactive Brokers or GDAX).

* **On-Demand Fetching**: Intercepts requests for missing historical data files and queries the brokerage downloader in real time.
* **Persistence**: Automatically writes downloaded payloads to the local data directory via `LeanDataWriter` so subsequent backtest runs retrieve data locally.

**Sources:** [Engine/DataFeeds/DownloaderDataProvider.cs:20-40]()

---

# Page: Cloud API and Object Store

# Cloud API and Object Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/Benchmarks/EmptySPXOptionChainBenchmark.cs](Algorithm.CSharp/Benchmarks/EmptySPXOptionChainBenchmark.cs)
- [Algorithm.CSharp/OptionAssignmentStatisticsRegressionAlgorithm.cs](Algorithm.CSharp/OptionAssignmentStatisticsRegressionAlgorithm.cs)
- [Algorithm.Python/Benchmarks/EmptySPXOptionChainBenchmark.py](Algorithm.Python/Benchmarks/EmptySPXOptionChainBenchmark.py)
- [Api/Api.cs](Api/Api.cs)
- [Api/ApiConnection.cs](Api/ApiConnection.cs)
- [Common/Api/Account.cs](Common/Api/Account.cs)
- [Common/Api/Backtest.cs](Common/Api/Backtest.cs)
- [Common/Api/BacktestReport.cs](Common/Api/BacktestReport.cs)
- [Common/Api/Compile.cs](Common/Api/Compile.cs)
- [Common/Api/Data.cs](Common/Api/Data.cs)
- [Common/Api/Estimate.cs](Common/Api/Estimate.cs)
- [Common/Api/LiveAlgorithm.cs](Common/Api/LiveAlgorithm.cs)
- [Common/Api/LiveAlgorithmResults.cs](Common/Api/LiveAlgorithmResults.cs)
- [Common/Api/LiveAlgorithmResultsJsonConverter.cs](Common/Api/LiveAlgorithmResultsJsonConverter.cs)
- [Common/Api/ObjectStoreResponse.cs](Common/Api/ObjectStoreResponse.cs)
- [Common/Api/Organization.cs](Common/Api/Organization.cs)
- [Common/Api/Project.cs](Common/Api/Project.cs)
- [Common/Api/ProjectFile.cs](Common/Api/ProjectFile.cs)
- [Common/Api/ReadChartResponse.cs](Common/Api/ReadChartResponse.cs)
- [Common/Api/RestResponse.cs](Common/Api/RestResponse.cs)
- [Common/Api/StringRepresentation.cs](Common/Api/StringRepresentation.cs)
- [Common/Interfaces/IApi.cs](Common/Interfaces/IApi.cs)
- [Common/Interfaces/IObjectStore.cs](Common/Interfaces/IObjectStore.cs)
- [Common/Orders/OrdersResponseWrapper.cs](Common/Orders/OrdersResponseWrapper.cs)
- [Common/Packets/AlgorithmNodePacket.cs](Common/Packets/AlgorithmNodePacket.cs)
- [Common/Packets/Controls.cs](Common/Packets/Controls.cs)
- [Common/Packets/LiveNodePacket.cs](Common/Packets/LiveNodePacket.cs)
- [Common/Storage/ObjectStore.cs](Common/Storage/ObjectStore.cs)
- [Common/Util/Composer.cs](Common/Util/Composer.cs)
- [Engine/Storage/LocalObjectStore.cs](Engine/Storage/LocalObjectStore.cs)
- [Queues/JobQueue.cs](Queues/JobQueue.cs)
- [Research/FutureHistory.cs](Research/FutureHistory.cs)
- [Research/OptionHistory.cs](Research/OptionHistory.cs)
- [Research/QuantBook.cs](Research/QuantBook.cs)
- [Tests/Api/AccountTests.cs](Tests/Api/AccountTests.cs)
- [Tests/Api/ApiTestBase.cs](Tests/Api/ApiTestBase.cs)
- [Tests/Api/DataTests.cs](Tests/Api/DataTests.cs)
- [Tests/Api/LiveAlgorithmResultsJsonConverterTests.cs](Tests/Api/LiveAlgorithmResultsJsonConverterTests.cs)
- [Tests/Api/LiveTradingTests.cs](Tests/Api/LiveTradingTests.cs)
- [Tests/Api/ObjectStoreTests.cs](Tests/Api/ObjectStoreTests.cs)
- [Tests/Api/OrganizationTests.cs](Tests/Api/OrganizationTests.cs)
- [Tests/Api/ProjectTests.cs](Tests/Api/ProjectTests.cs)
- [Tests/Common/Storage/LocalObjectStoreTests.cs](Tests/Common/Storage/LocalObjectStoreTests.cs)
- [Tests/Common/Util/ComposerTests.cs](Tests/Common/Util/ComposerTests.cs)
- [Tests/Research/QuantBookFundamentalTests.cs](Tests/Research/QuantBookFundamentalTests.cs)
- [Tests/Research/QuantBookHistoryTests.cs](Tests/Research/QuantBookHistoryTests.cs)
- [Tests/Research/QuantBookIndicatorsTests.cs](Tests/Research/QuantBookIndicatorsTests.cs)
- [Tests/Research/RegressionScripts/Test_QuantBookIndicator.py](Tests/Research/RegressionScripts/Test_QuantBookIndicator.py)

</details>



## 1. Introduction and Scope
This document covers the QuantConnect REST API client architecture, remote communication layers, job queue dispatching, and state persistence systems within LEAN. These components bridge local LEAN execution environments with the QuantConnect cloud platform, enabling automated project synchronization, remote algorithm compilation, backtest/live job launching, and scalable state storage via the `ObjectStore`.

---

## 2. REST API Client Architecture (`IApi`, `Api.cs`, `ApiConnection`)
The LEAN engine interacts with QuantConnect's web services through the `IApi` interface, implemented primarily by the `Api` class [Api/Api.cs:38-44] and supported by `ApiConnection` [Api/Api.cs:71]. 

### Key Components
- **`IApi`**: Contract defining all remote cloud operations, including project CRUD, file synchronization, compilation, backtest scheduling, and log retrieval [Common/Interfaces/IApi.cs:33-142].
- **`Api`**: Concrete implementation of `IApi` and `IDownloadProvider` that formats payloads into camelCase JSON, manages an `HttpClient` connection pool, and executes API calls [Api/Api.cs:38-83].
- **`ApiConnection`**: Manages underlying HTTP networking, credentials (`userId` and token), `SocketsHttpHandler` lifecycle, and request execution [Api/ApiConnection.cs:36-136].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        IApi["IApi Interface"]
        Api["Api Class (Api.cs)"]
        ApiConn["ApiConnection Class (ApiConnection.cs)"]
        HttpClient["HttpClient & SocketsHttpHandler"]
    end

    IApi --> |"implemented by"| Api
    Api --> |"delegates transport to"| ApiConn
    ApiConn --> |"executes requests via"| HttpClient

    Sources: [Api/Api.cs:38-98](), [Api/ApiConnection.cs:36-136](), [Common/Interfaces/IApi.cs:33-40]()
```

### Request Flow and Connection Pooling
`Api` maintains a thread-safe `BlockingCollection` pool of `HttpClient` instances [Api/Api.cs:50-83]. When an API method (e.g., `CreateProject` or `ReadProject`) is called, it constructs a JSON payload using `JsonSerializerSettings` with `CamelCaseNamingStrategy` [Api/Api.cs:56-66] and submits it via `ApiConnection`.

```mermaid
sequenceDiagram
    participant Algorithm as "QCAlgorithm / LEAN"
    participant ApiClient as "Api (Api.cs)"
    participant Connection as "ApiConnection (ApiConnection.cs)"
    participant Remote as "QuantConnect REST API"

    Algorithm->>ApiClient: CreateProject(name, language)
    ApiClient->>ApiClient: Build camelCase JSON payload
    ApiClient->>Connection: TryJsonPost("projects/create", payload)
    Connection->>Remote: HTTP POST /projects/create (Bearer Token)
    Remote-->>Connection: ProjectResponse (JSON)
    Connection-->>ApiClient: Deserialized ProjectResponse
    ApiClient-->>Algorithm: Return ProjectResponse
```

> **Sources:** [Api/Api.cs:38-122](), [Api/ApiConnection.cs:36-144](), [Common/Interfaces/IApi.cs:33-48]()

---

## 3. Project, Backtest, Live, and Optimization Endpoints
The `Api` client exposes categorized groups of endpoints corresponding to platform services:

### Project Management
- **`CreateProject(name, language, organizationId)`**: Initializes a new cloud project [Api/Api.cs:114-122].
- **`ReadProject(projectId)` / `ListProjects(start, end)`**: Fetches project metadata or paginated lists of projects [Api/Api.cs:130-148].
- **`UpdateProject(projectId, name, description)`**: Modifies project properties [Api/Api.cs:158-172].
- **File CRUD**: Methods such as `AddProjectFile`, `ReadProjectFile`, `UpdateProjectFileContent`, and `DeleteProjectFile` manage source files within a project.

### Backtest, Live, and Optimization
- **Compilation**: Triggers remote compilation of project source files into executable binaries.
- **Backtests**: Initiates, monitors, and retrieves historical backtest results, charts, orders, and logs.
- **Live Trading**: Deploys algorithms to live brokerage nodes, monitors live packet states, and liquidates or stops live deployments.
- **Optimizations**: Configures parameter sets (`ParameterSet`), objectives, and constraints to launch grid or Euler searches across distributed optimization nodes.

> **Sources:** [Api/Api.cs:114-172](), [Common/Interfaces/IApi.cs:41-142]()

---

## 4. Job Queue Handlers (`IJobQueueHandler`, `JobQueue.cs`, `AlgorithmNodePacket`)
LEAN uses the `IJobQueueHandler` interface to poll for execution tasks (jobs), whether running locally via the CLI/IDE or remotely in the QuantConnect cloud.

### `JobQueue` Implementation
The `JobQueue` class implements `IJobQueueHandler` [Queues/JobQueue.cs:37]. Its primary method, `NextJob(out string algorithmPath)`, inspects configuration settings (`config.json`) or remote job feeds to construct an `AlgorithmNodePacket` [Queues/JobQueue.cs:125].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        JQ["JobQueue (JobQueue.cs)"]
        Packet["AlgorithmNodePacket (AlgorithmNodePacket.cs)"]
        Controls["Controls (Controls.cs)"]
        Engine["Engine.Run Loop"]
    end

    JQ --> |"reads config / next task"| Packet
    Packet --> |"defines limits via"| Controls
    Packet --> |"dispatched to"| Engine

    Sources: [Queues/JobQueue.cs:37-161](), [Common/Packets/AlgorithmNodePacket.cs:28-58](), [Common/Packets/Controls.cs:24-30]()
```

### Packet Types and Controls
- **`AlgorithmNodePacket`**: The base work task container for LEAN, tracking `UserId`, `ProjectId`, `AlgorithmId`, `Language`, `Parameters`, and operational `Controls` [Common/Packets/AlgorithmNodePacket.cs:28-141].
- **`Controls`**: Enforces strict execution guardrails, including memory limits (`RamAllocation`), symbol subscription limits (`MinuteLimit`, `SecondLimit`, `TickLimit`), log size allowances (`BacktestLogLimit`), and `StorageLimit` for the `ObjectStore` [Common/Packets/Controls.cs:24-158].

> **Sources:** [Queues/JobQueue.cs:37-161](), [Common/Packets/AlgorithmNodePacket.cs:28-166](), [Common/Packets/Controls.cs:24-159]()

---

## 5. Object Store (`IObjectStore`, `LocalObjectStore`, `ObjectStore`)
The `IObjectStore` interface provides key-value storage for algorithms to persist states, machine learning models, parameters, and intermediate computations across deployments.

### Implementation Architecture
- **`IObjectStore`**: Interface defining methods for saving, reading, deleting, and enumerating objects (e.g., `SaveBytes`, `ReadBytes`, `Delete`) [Common/Interfaces/IObjectStore.cs] (implied by usage).
- **`LocalObjectStore`**: A local disk implementation of `IObjectStore` located in `Engine/Storage/LocalObjectStore.cs` [Engine/Storage/LocalObjectStore.cs:36]. It maps object keys to file paths under a configured root storage directory (`./storage`) [Engine/Storage/LocalObjectStore.cs:76].
- **`ObjectStore`**: A high-level wrapper consumed directly by algorithms and research notebooks (`QuantBook`) [Research/QuantBook.cs:156].

### Storage Limits and Persistence
`LocalObjectStore` enforces limits defined in the `Controls` object [Engine/Storage/LocalObjectStore.cs:43-48]:
- `MaxSize`: Maximum total storage limit in bytes (`StorageLimit`).
- `MaxFiles`: Maximum number of files permitted (`StorageFileCount`).
- **Persistence Timer**: Periodically flushes dirty state changes to disk asynchronously based on `PersistenceIntervalSeconds` [Engine/Storage/LocalObjectStore.cs:97-112].
- **Storage Access Permissions**: Enforces `StoragePermissions` (Read, Write, Delete) [Engine/Storage/LocalObjectStore.cs:53-66].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        QB["QuantBook / QCAlgorithm"]
        OS["ObjectStore Wrapper"]
        LOS["LocalObjectStore (LocalObjectStore.cs)"]
        Disk["Local Disk Storage Directory"]
    end

    QB --> |"calls ReadBytes / SaveBytes"| OS
    OS --> |"delegates to"| LOS
    LOS --> |"enforces Controls limits & persistence"| Disk

    Sources: [Research/QuantBook.cs:156-166](), [Engine/Storage/LocalObjectStore.cs:36-112]()
```

> **Sources:** [Engine/Storage/LocalObjectStore.cs:36-164](), [Tests/Common/Storage/LocalObjectStoreTests.cs:32-110](), [Common/Packets/Controls.cs:108-126]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.vs/readme.md](.vs/readme.md)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/launch_research.sh](.vscode/launch_research.sh)
- [.vscode/readme.md](.vscode/readme.md)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Algorithm.Python/readme.md](Algorithm.Python/readme.md)
- [Research/BasicCSharpQuantBookTemplate.ipynb](Research/BasicCSharpQuantBookTemplate.ipynb)
- [Research/BasicQuantBookTemplate.ipynb](Research/BasicQuantBookTemplate.ipynb)
- [Research/Initialize.csx](Research/Initialize.csx)
- [Research/KitchenSinkCSharpQuantBookTemplate.ipynb](Research/KitchenSinkCSharpQuantBookTemplate.ipynb)
- [Research/KitchenSinkQuantBookTemplate.ipynb](Research/KitchenSinkQuantBookTemplate.ipynb)
- [Research/readme.md](Research/readme.md)
- [readme.md](readme.md)

</details>



This page provides a high-level overview of the development tools, environment setup, and infrastructure used for LEAN algorithm development, testing, and research. LEAN supports cross-platform development on Windows, macOS, and Linux, enabling both C# and Python algorithm authoring, debugging, containerized execution, interactive research, and trade performance reporting.

```mermaid
graph TB
    subgraph "DevelopmentEnvironment[\"Development Environment Setup\"]"
        DockerEnv["DockerEnvironment<br/>\"8.1 Docker Environment\""]
        LocalDev["LocalDevelopmentSetup<br/>\"8.2 Local Development Setup\""]
        PythonEnv["PythonEnvironmentSetup<br/>\"8.3 Python Environment Setup\""]
        ResearchEnv["ResearchEnvironment<br/>\"8.4 Research Environment\""]
        ReportGen["ReportGeneration<br/>\"8.5 Report Generation\""]
    end
    
    subgraph "Core Components"
        LauncherDLL["QuantConnect.Lean.Launcher.dll<br/>Launcher/bin/Debug/"]
        ConfigJSON["config.json<br/>Launcher/config.json"]
        QuantBookAPI["QuantBook<br/>QuantConnect.Research"]
    end

    DockerEnv --> LauncherDLL
    LocalDev --> LauncherDLL
    PythonEnv --> LauncherDLL
    ResearchEnv --> QuantBookAPI
    LocalDev --> ConfigJSON
    
    classDef default stroke:#333,fill:#fff;
```
Sources: [readme.md:125-154](), [.vscode/readme.md:1-48](), [Algorithm.Python/readme.md:28-108]()

---

## 8.1 Docker Environment

LEAN provides a structured hierarchy of Docker images to support containerized algorithm execution, backtesting, live trading, and research environments. The container hierarchy builds from a foundational base image containing Python and scientific computing libraries up to specialized research and LEAN execution images.

For details on Docker image hierarchy, foundation images, custom Dockerfiles, ARM/CUDA support, and container usage, see [Docker Environment](#8.1).

Sources: [readme.md:62-101](), [.vscode/readme.md:1-48]()

---

## 8.2 Local Development Setup

Algorithm development and engine debugging can be performed locally using Visual Studio Code, Visual Studio, or the LEAN CLI. Configuration is managed via `.vscode/launch.json`, `.vscode/tasks.json`, and `Launcher/config.json`, supporting seamless multi-language debugging for C# (`coreclr`) and Python (`DebugPy`).

For details on IDE setup, task/launch configurations, dev containers, and LEAN CLI usage, see [Local Development Setup](#8.2).

```mermaid
graph LR
    subgraph "IDE Configuration Space"
        VSCodeLaunch[".vscode/launch.json<br/>\"Launch LEAN / Attach to Python\""]
        VSCodeTasks[".vscode/tasks.json<br/>\"build / test / start research\""]
        ConfigJson["Launcher/config.json<br/>\"algorithm-type-name / debugging\""]
    end
    
    subgraph "Execution Space"
        LauncherDll["QuantConnect.Lean.Launcher.dll<br/>Launcher/bin/Debug/"]
        DotNetBuild["dotnet build<br/>QuantConnect.Lean.sln"]
    end

    VSCodeLaunch --> LauncherDll
    VSCodeTasks --> DotNetBuild
    DotNetBuild --> LauncherDll
    ConfigJson --> LauncherDll
    
    classDef default stroke:#333,fill:#fff;
```
Sources: [.vscode/launch.json:1-63](), [.vscode/tasks.json:1-91](), [.vscode/readme.md:75-151]()

---

## 8.3 Python Environment Setup

Python algorithm integration relies on Python.NET (`Python.Runtime.dll`) to bridge C# and Python runtimes. Proper environment configuration requires setting the `PYTHONNET_PYDLL` environment variable, installing compatible dependencies such as `pandas` and `wrapt`, and utilizing `quantconnect-stubs` for IDE autocomplete.

For details on package installations, virtual environments, `PYTHONNET_PYDLL` configuration, and debugging methods (`debugpy`, `ptvsd`, `pdb`), see [Python Environment Setup](#8.3).

Sources: [Algorithm.Python/readme.md:1-138]()

---

## 8.4 Research Environment

The research environment integrates JupyterLab with LEAN's `.NET Interactive` kernel and the `QuantBook` API (`QuantConnect.Research`). This allows quants to prototype trading strategies, inspect historical data as multi-index `pandas.DataFrame` objects, calculate technical indicators, and interact with the QuantConnect Web API interactively.

For details on JupyterLab configuration, `QuantBook` methods, startup scripts (`Initialize.csx`, `start.py`), and research notebooks, see [Research Environment](#8.4).

```mermaid
graph TB
    subgraph "Research Notebooks"
        PyNotebook["BasicQuantBookTemplate.ipynb<br/>Python Research"]
        CsNotebook["BasicCSharpQuantBookTemplate.ipynb<br/>C# Research"]
    end
    
    subgraph "Research Infrastructure"
        QuantBook["QuantBook<br/>QuantConnect.Research"]
        StartPy["start.py<br/>PythonNet Initialization"]
        InitCsx["Initialize.csx<br/>Assembly Loader"]
    end

    PyNotebook --> StartPy
    StartPy --> QuantBook
    CsNotebook --> InitCsx
    InitCsx --> QuantBook
    
    classDef default stroke:#333,fill:#fff;
```
Sources: [Research/readme.md:1-108](), [Research/BasicQuantBookTemplate.ipynb:1-133](), [Research/BasicCSharpQuantBookTemplate.ipynb:1-101](), [Research/Initialize.csx:1-25]()

---

## 8.5 Report Generation

LEAN includes a dedicated Report generation tool (`QuantConnect.Report`) that analyzes backtest results and trade logs to generate comprehensive performance PDFs and HTML dashboards. It uses `PortfolioLooper` to replay trades, computes drawdown, return distributions, and Sharpe ratios via `ReportElements`, and renders charts through Python helper scripts and HTML templates.

For details on the Report project architecture, PortfolioLooper trade replaying, ReportElements, and HTML template rendering, see [Report Generation](#8.5).

Sources: [readme.md:12-125]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/api-tests.yml](.github/workflows/api-tests.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/gh-actions.yml](.github/workflows/gh-actions.yml)
- [.github/workflows/rebase-org-branches.yml](.github/workflows/rebase-org-branches.yml)
- [.github/workflows/regression-tests.yml](.github/workflows/regression-tests.yml)
- [.github/workflows/report-generator.yml](.github/workflows/report-generator.yml)
- [.github/workflows/research-regression-tests.yml](.github/workflows/research-regression-tests.yml)
- [.github/workflows/syntax-tests.yml](.github/workflows/syntax-tests.yml)
- [.github/workflows/virtual-environments.yml](.github/workflows/virtual-environments.yml)
- [Common/Python/PythonConsolidator.cs](Common/Python/PythonConsolidator.cs)
- [DockerfileJupyter](DockerfileJupyter)
- [DockerfileLeanFoundation](DockerfileLeanFoundation)
- [DockerfileLeanFoundationARM](DockerfileLeanFoundationARM)
- [Tests/Optimizer/Models.cs](Tests/Optimizer/Models.cs)
- [Tests/Python/PythonPackagesTests.cs](Tests/Python/PythonPackagesTests.cs)
- [Tests/RegressionTestMessageHandler.cs](Tests/RegressionTestMessageHandler.cs)
- [Tests/TestData/stock_prices.csv](Tests/TestData/stock_prices.csv)
- [compare_benchmarks.py](compare_benchmarks.py)
- [find_datasource_repos.py](find_datasource_repos.py)
- [mypy.ini](mypy.ini)
- [rebase_organization_branches.sh](rebase_organization_branches.sh)
- [run_benchmarks.py](run_benchmarks.py)
- [run_syntax_check.py](run_syntax_check.py)

</details>



This page details the Docker environment provided by QuantConnect for running LEAN algorithms. Docker containers ensure consistent, reproducible environments across development, testing, and production deployments, eliminating configuration disparities. This document covers available Docker images, their internal structure, installed packages, and container usage.

## Docker Image Architecture

QuantConnect provides a hierarchy of Docker images defined across foundation and service-specific Dockerfiles: `DockerfileLeanFoundation`, `DockerfileLeanFoundationARM`, `DockerfileJupyter`, and the core engine `Dockerfile`.

**Image Hierarchy and Build Dependencies**

```mermaid
flowchart TD
    BaseImage["phusion/baseimage:jammy-1.0.1"]
    Foundation["quantconnect/lean:foundation\nDockerfileLeanFoundation"]
    FoundationARM["quantconnect/lean:foundation-arm\nDockerfileLeanFoundationARM"]
    Lean["quantconnect/lean\nDockerfile"]
    Jupyter["quantconnect/lean:jupyter\nDockerfileJupyter\nARG LEAN_TAG=latest"]
    
    BaseImage -->|"FROM"| Foundation
    BaseImage -->|"FROM"| FoundationARM
    Foundation -->|"FROM"| Lean
    Lean -->|"FROM quantconnect/lean:$LEAN_TAG"| Jupyter
```

The foundation images define specific environment variables for the Python runtime:
- `PYTHONNET_PYDLL="/opt/miniconda3/lib/libpython3.11.so"` 

Sources: [DockerfileLeanFoundation:8](), [DockerfileLeanFoundation:27](), [DockerfileLeanFoundationARM:5](), [DockerfileLeanFoundationARM:23](), [Dockerfile:7](), [DockerfileJupyter:6-7]()

## Foundation Image

The foundation image (`quantconnect/lean:foundation`) serves as the core environment for executing LEAN algorithms. It packages all system and scientific dependencies required for backtesting and live trading.

### Operating System and Core Components

**Base System Configuration**

The foundation image builds upon `phusion/baseimage:jammy-1.0.1` and uses `/sbin/my_init` as the process supervisor.

Key components installed:

| Component | Version/Details | Installation Method |
|-----------|----------------|---------------------|
| OS | Ubuntu 22.04 LTS (Jammy) | Base image |
| Python | 3.11.11 via Miniconda | `Miniconda3-py311_24.9.2-0-Linux-x86_64.sh` |
| Java Runtime | JDK 17.0.12 Oracle | H2O library support |
| Core Tools | git, wget, curl, unzip, build-essential | `apt-get install` |

**Core Runtime Environment Variables**

```bash
PYTHONNET_PYDLL="/opt/miniconda3/lib/libpython3.11.so"
PATH="/opt/miniconda3/bin:${PATH}"
PIP_DEFAULT_TIMEOUT=120
```

The `PYTHONNET_PYDLL` variable configures PythonNet to locate the shared library required for C#-Python interop.

```mermaid
flowchart TD
    BaseImage["phusion/baseimage:jammy-1.0.1\nCMD /sbin/my_init"]
    Miniconda["Miniconda3\nPython 3.11\n/opt/miniconda3"]
    PythonDLL["PYTHONNET_PYDLL\n/opt/miniconda3/lib/libpython3.11.so"]
    Java["JDK 17.0.12\njdk-17.0.12_linux-x64_bin.deb"]
    OS_Deps["OS Dependencies\nlibglib2.0-dev, libopenmpi-dev,\nxvfb, libxrender1"]
    
    BaseImage --> OS_Deps
    BaseImage --> Miniconda
    Miniconda --> PythonDLL
    BaseImage --> Java
```

Sources: [DockerfileLeanFoundation:8](), [DockerfileLeanFoundation:13](), [DockerfileLeanFoundation:17-24](), [DockerfileLeanFoundation:27](), [DockerfileLeanFoundation:30-33](), [DockerfileLeanFoundation:38-41](), [DockerfileLeanFoundation:44]()

### Python Environment

The foundation image includes a comprehensive suite of Python packages installed via `pip install --no-cache-dir`.

**Key Package Categories**

| Category | Selected Packages | Line Reference |
|----------|------------------|----------------|
| Data Analysis | `pandas==2.3.3`, `numpy==1.26.4`, `scipy==1.13.1`, `polars==1.36.1` | [DockerfileLeanFoundation:49-51](), [DockerfileLeanFoundation:163]() |
| Machine Learning | `scikit-learn==1.6.1`, `xgboost==3.0.5`, `lightgbm==4.6.0`, `catboost==1.2.8` | [DockerfileLeanFoundation:80](), [DockerfileLeanFoundation:103](), [DockerfileLeanFoundation:71](), [DockerfileLeanFoundation:117]() |
| Deep Learning | `tensorflow==2.19.1`, `torch==2.8.0`, `keras==3.13.0` | [DockerfileLeanFoundation:66](), [DockerfileLeanFoundation:144](), [DockerfileLeanFoundation:70]() |
| Optimization | `cvxpy==1.7.5`, `cvxopt==1.3.2`, `PuLP==3.3.0`, `optuna==4.6.0` | [DockerfileLeanFoundation:95](), [DockerfileLeanFoundation:68](), [DockerfileLeanFoundation:77](), [DockerfileLeanFoundation:122]() |
| Finance | `QuantLib==1.40`, `py_vollib==1.0.1`, `QuantStats==0.0.77` | [DockerfileLeanFoundation:102](), [DockerfileLeanFoundation:190](), [DockerfileLeanFoundation:166]() |

**CUDA and Hardware Acceleration**

The image bundles `numba-cuda[cu12]==0.14.1` and `jaxlib` for GPU acceleration support.

Sources: [DockerfileLeanFoundation:47-210](), [DockerfileLeanFoundation:59](), [DockerfileLeanFoundation:107]()

## LEAN Engine Image

The main `Dockerfile` extends the foundation image to construct the operational LEAN execution container.

### Image Construction

**Debugging Tools**
The container includes remote debugging runtimes (`ptvsd`, `debugpy`, `pydevd-pycharm` for Python, and `vsdbg` for C#).

**Binary Distribution**
The `Dockerfile` copies build outputs from host directories into specific container destinations:

| Source Path | Container Destination |
|-------------|-----------------------|
| `./Lean/Launcher/bin/Debug/` | `/Lean/Launcher/bin/Debug/` |
| `./Lean/Optimizer.Launcher/bin/Debug/` | `/Lean/Optimizer.Launcher/bin/Debug/` |
| `./Lean/Report/bin/Debug/` | `/Lean/Report/bin/Debug/` |
| `./Lean/Data/` | `/Lean/Data/` |

**Entry Point**
Container execution invokes `QuantConnect.Lean.Launcher.dll` via the .NET runtime.

Sources: [Dockerfile:7](), [Dockerfile:12](), [Dockerfile:15](), [Dockerfile:19-22](), [Dockerfile:27]()

## Jupyter Docker Image

The Jupyter image (`quantconnect/lean:jupyter`) builds on the core LEAN image to provide an interactive JupyterLab environment.

### Image Configuration

**Installed Components**
- **Tini**: Manages container process lifecycle and signal forwarding.
- **clr-loader**: Version `0.2.9` for PythonNet runtime initialization.
- **.NET Interactive**: Version `1.0.661703` providing C# kernel execution in notebooks.

**Directory Structure and Configuration**
Working directory is set to `/Lean/Launcher/bin/Debug/` and appended to `PYTHONPATH`. IPython startup scripts link `start.py` to initialize LEAN bindings automatically.

**Startup Script (`start.sh`)**
The entry script executes:
1. Directory creation for `Notebooks`.
2. Default `config.json` generation for research execution.
3. JupyterLab headless launch on port `8888` with token authentication disabled.

Sources: [DockerfileJupyter:12-22](), [DockerfileJupyter:25](), [DockerfileJupyter:29-30](), [DockerfileJupyter:33-34](), [DockerfileJupyter:37-38](), [DockerfileJupyter:43-50]()

## ARM Foundation Image

The ARM foundation image (`quantconnect/lean:foundation-arm`) supports ARM64 hardware targets (such as Apple Silicon or AWS Graviton processors).

### Architecture-Specific Differences

**Miniconda Installer**
Utilizes architecture-specific binaries: `Miniconda3-py311_24.9.2-0-Linux-aarch64.sh`.

**Java Installation**
Installs Oracle JDK for aarch64 via package conversion utilities (`alien`).

**Package Set**
The ARM package manifest is restricted to packages buildable within target constraints. `cmake==3.28.4` is retrieved via conda to support native C++ extension builds.

Sources: [DockerfileLeanFoundationARM:26](), [DockerfileLeanFoundationARM:32-35](), [DockerfileLeanFoundationARM:44](), [DockerfileLeanFoundationARM:48-180]()

## Testing and CI/CD Integration

LEAN utilizes the containerized environment extensively within GitHub Actions workflows for automated verification.

### Workflow Orchestration

```mermaid
flowchart TD
    GH_Action[".github/workflows/gh-actions.yml"]
    Docker_Run["docker run quantconnect/lean:foundation"]
    Build_Lean["dotnet build QuantConnect.Lean.sln"]
    Run_Tests["dotnet test QuantConnect.Tests.dll"]
    
    GH_Action --> Docker_Run
    Docker_Run --> Build_Lean
    Build_Lean --> Run_Tests
```

**Key Workflows**
- **Build & Test**: Compiles solution and executes unit test assemblies within `quantconnect/lean:foundation`.
- **Python Virtual Environments**: Validates package isolation models.
- **Research Regression**: Uses `papermill` and `.NET Interactive` to test notebook infrastructure.

### Python Package Validation
`PythonPackagesTests.cs` exercises installed third-party Python modules (such as `tinygrad`, `tigramite`, `tsfel`, and `cvxportfolio`) via `AssertCode` execution bindings.

Sources: [.github/workflows/gh-actions.yml:32-43](), [.github/workflows/virtual-environments.yml:32-37](), [.github/workflows/research-regression-tests.yml:31-37](), [Tests/Python/PythonPackagesTests.cs:24-127]()

## Container Usage and Data Flow

Execution within container instances coordinates between configuration providers, engine runners, and result handlers.

**Data Flow in Regression Testing**

```mermaid
flowchart LR
    Config["QuantConnect.Configuration.Config"]
    Runner["QuantConnect.Tests.AlgorithmRunner"]
    Engine["QuantConnect.Lean.Engine.Engine"]
    Results["QuantConnect.Lean.Engine.Results.RegressionResultHandler"]
    LogFile["regression/{AlgorithmId}.log"]

    Runner -->|"Set Config"| Config
    Runner -->|"Initialize"| Engine
    Engine -->|"Sample Performance"| Results
    Results -->|"Write Line"| LogFile
```

The `RegressionResultHandler` records portfolio states and performance metrics to `.details.log` files inside container storage volumes for validation.

Sources: [Tests/AlgorithmRunner.cs:87-97](), [Engine/Results/RegressionResultHandler.cs:39](), [Engine/Results/RegressionResultHandler.cs:61-63](), [Engine/Results/RegressionResultHandler.cs:112-140]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.gitignore](.gitignore)
- [.vs/readme.md](.vs/readme.md)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/launch_research.sh](.vscode/launch_research.sh)
- [.vscode/readme.md](.vscode/readme.md)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Algorithm.CSharp/BasicTemplateFuturesHistoryAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesHistoryAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesHistoryWithExtendedMarketHoursAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesHistoryWithExtendedMarketHoursAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesWithExtendedMarketAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesWithExtendedMarketAlgorithm.cs)
- [Algorithm.CSharp/FutureChainInternalSubscriptionsRegressionAlgorithm.cs](Algorithm.CSharp/FutureChainInternalSubscriptionsRegressionAlgorithm.cs)
- [Algorithm.CSharp/FutureSharingTickerRegressionAlgorithm.cs](Algorithm.CSharp/FutureSharingTickerRegressionAlgorithm.cs)
- [Algorithm.Python/AddRemoveSecurityRegressionAlgorithm.py](Algorithm.Python/AddRemoveSecurityRegressionAlgorithm.py)
- [Algorithm.Python/BasicTemplateAlgorithm.py](Algorithm.Python/BasicTemplateAlgorithm.py)
- [Algorithm.Python/BasicTemplateDailyAlgorithm.py](Algorithm.Python/BasicTemplateDailyAlgorithm.py)
- [Algorithm.Python/BasicTemplateForexAlgorithm.py](Algorithm.Python/BasicTemplateForexAlgorithm.py)
- [Algorithm.Python/BasicTemplateFuturesHistoryAlgorithm.py](Algorithm.Python/BasicTemplateFuturesHistoryAlgorithm.py)
- [Algorithm.Python/build.bat](Algorithm.Python/build.bat)
- [Algorithm.Python/build.sh](Algorithm.Python/build.sh)
- [Algorithm.Python/readme.md](Algorithm.Python/readme.md)
- [Research/BasicCSharpQuantBookTemplate.ipynb](Research/BasicCSharpQuantBookTemplate.ipynb)
- [Research/BasicQuantBookTemplate.ipynb](Research/BasicQuantBookTemplate.ipynb)
- [Research/Initialize.csx](Research/Initialize.csx)
- [Research/KitchenSinkCSharpQuantBookTemplate.ipynb](Research/KitchenSinkCSharpQuantBookTemplate.ipynb)
- [Research/KitchenSinkQuantBookTemplate.ipynb](Research/KitchenSinkQuantBookTemplate.ipynb)
- [Research/docker.cfg](Research/docker.cfg)
- [Research/readme.md](Research/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document covers the setup and configuration of local development environments for working with the LEAN engine. It explains how to configure Visual Studio Code and Visual Studio for building, launching, and debugging LEAN algorithms in both C# and Python using `.vscode/launch.json` and `.vscode/tasks.json`.

For information about Docker environment setup and container images, see [8.1 Docker Environment](). For Python-specific environment configuration including package installations and virtual environments, see [8.3 Python Environment Setup](). For research and notebook-based development, see [8.4 Research Environment]().

**Sources:** [readme.md:125-136](), [.vscode/readme.md:1-11](), [.vs/readme.md:1-8]()

## Development Environment Options

LEAN supports three primary development approaches, each suited to different use cases:

```mermaid
graph TB
    subgraph "Option 1: LEAN CLI (readme.md)"
        CLI["lean CLI"]
        CLIDocker["quantconnect/research:latest<br/>quantconnect/lean"]
        CLICloud["Cloud Deployment"]
        CLI --> CLIDocker
        CLI --> CLICloud
    end
    
    subgraph "Option 2: VS Code Dev Container (.devcontainer)"
        DevContainer["devcontainer.json"]
        ResearchImage["quantconnect/research:latest"]
        DevContainer --> ResearchImage
    end
    
    subgraph "Option 3: Local Installation (.vscode/readme.md)"
        LocalIDE["Visual Studio Code / Visual Studio"]
        DotNet[".NET 10 SDK<br/>QuantConnect.Lean.sln"]
        Python["Python 3.11.11<br/>PYTHONNET_PYDLL"]
        LocalIDE --> DotNet
        LocalIDE --> Python
    end
    
    Developer["Developer"] --> CLI
    Developer --> DevContainer
    Developer --> LocalIDE
    
    CLI -.-> AlgoDev["Algorithm Development"]
    DevContainer -.-> OSS["Open Source Contributors"]
    LocalIDE -.-> EngineDev["Engine Development"]
```
*(Diagram 1: Natural Language Space to Code Entity Space mapping development options to `.devcontainer`, `QuantConnect.Lean.sln`, and `lean` CLI commands)*

**Option 1: LEAN CLI** - Command-line interface for managing projects, running backtests, and deploying live algorithms. It runs algorithms in Docker containers with all dependencies pre-installed. Recommended for algorithm development. [readme.md:59-63]()

**Option 2: Dev Container** - VS Code development container with all dependencies pre-configured using `.devcontainer/Dockerfile`. Uses `quantconnect/research:latest` image. Ideal for contributors who want a consistent environment. [.vscode/readme.md:21-49]()

**Option 3: Local Installation** - Direct installation of .NET and Python on your operating system. Provides maximum control and performance. Suitable for engine development. [.vscode/readme.md:52-69]()

**Sources:** [readme.md:59-103](), [.vscode/readme.md:3-10](), [.vs/readme.md:3-8](), [.devcontainer/devcontainer.json:1-30]()

## Prerequisites

### Required Dependencies

| Dependency | Version | Purpose | Installation |
|------------|---------|---------|--------------|
| .NET SDK | 10.0 | Build and run LEAN engine (`QuantConnect.Lean.sln`) | [dotnet.microsoft.com](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) | [readme.md:144-144](), [.vscode/readme.md:54-54]() |
| Python | 3.11.11 | Run Python algorithms (`Algorithm.Python/`) | [python.org](https://www.python.org/downloads/release/python-31111/) | [Algorithm.Python/readme.md:32-40]() |
| Docker | Latest | CLI and container-based development (`quantconnect/research`) | [docs.docker.com/get-docker](https://docs.docker.com/get-docker/) | [.vscode/readme.md:28-33]() |
| Git | Latest | Clone repository (`QuantConnect/Lean`) | [git-scm.com/downloads](https://git-scm.com/downloads) | [readme.md:131-136]() |

### Platform-Specific Requirements

**macOS:**
- Visual Studio Code (Visual Studio for Mac discontinued). [readme.md:140-142]()
- C# Dev Kit extension (`ms-dotnettools.csdevkit`). [readme.md:143-143]()
- Set `PYTHONNET_PYDLL` in `~/.bash-profile` to point to `libpython3.11.dylib`. [Algorithm.Python/readme.md:57-61]()

**Linux (Debian/Ubuntu):**
- Miniconda for Python environment management (`qc_lean`). [Algorithm.Python/readme.md:74-84]()
- Configure `/etc/environment` for `PYTHONNET_PYDLL` pointing to `libpython3.11.so`. [Algorithm.Python/readme.md:86-90]()

**Windows:**
- Visual Studio or Visual Studio Code with C# extensions. [.vs/readme.md:26-26](), [.vscode/readme.md:60-63]()
- Set `PYTHONNET_PYDLL` environment variable via System Properties to point to `python311.dll`. [Algorithm.Python/readme.md:42-47]()
- Install `pandas=2.2.3` and `wrapt=1.16.0`. [Algorithm.Python/readme.md:48-49]()

**Sources:** [readme.md:138-178](), [Algorithm.Python/readme.md:32-92]()

## VS Code Setup and Configuration

### Configuration Files

The repository includes pre-configured `.vscode` files to automate the build, test, and debugging workflows.

#### launch.json Configuration
The [.vscode/launch.json]() file defines how the debugger interacts with compiled binaries:

| Configuration | Type | Program / Target | Purpose |
|---------------|------|------------------|---------|
| **Launch LEAN** | `coreclr` | `QuantConnect.Lean.Launcher.dll` | Builds and launches the launcher for C# debugging with `config.json`. [.vscode/launch.json:19-33]() |
| **Run Tests** | `coreclr` | `dotnet test QuantConnect.Tests.csproj` | Runs unit tests excluding Travis-excluded and research regression tests. [.vscode/launch.json:34-50]() |
| **Attach to Python** | `python` | Port `5678` | Attaches to a running LEAN process via `debugpy` for Python algorithm debugging. [.vscode/launch.json:51-62]() |

#### tasks.json Build Tasks
The [.vscode/tasks.json]() file defines build automation tasks:
- **build**: Incremental compilation of `QuantConnect.Lean.sln` using `dotnet build`. [.vscode/tasks.json:8-27]()
- **rebuild**: Full clean build with `--no-incremental`. [.vscode/tasks.json:28-45]()
- **clean**: Cleans build outputs via `dotnet clean`. [.vscode/tasks.json:46-59]()
- **test**: Runs unit tests on `QuantConnect.Tests.csproj`. [.vscode/tasks.json:60-77]()
- **start research**: Triggers `.vscode/launch_research.sh` to start Jupyter Lab. [.vscode/tasks.json:78-90]()

**Sources:** [.vscode/launch.json:1-63](), [.vscode/tasks.json:1-91]()

### Algorithm Selection
The [Launcher/config.json]() file specifies which algorithm the engine executes:

**C# Algorithm Configuration:**
```json
"algorithm-type-name": "BasicTemplateAlgorithm",
"algorithm-language": "CSharp",
"algorithm-location": "QuantConnect.Algorithm.CSharp.dll"
```
**Python Algorithm Configuration:**
```json
"algorithm-type-name": "BasicTemplateAlgorithm",
"algorithm-language": "Python",
"algorithm-location": "../../../Algorithm.Python/BasicTemplateAlgorithm.py"
```

**Sources:** [.vscode/readme.md:85-99](), [.vs/readme.md:48-62]()

## Debugging Workflows

### C# Debugging

C# debugging utilizes the `coreclr` debugger executing `QuantConnect.Lean.Launcher.Launcher`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        LauncherDll["QuantConnect.Lean.Launcher.dll<br/>Launcher.Main()"]
        Engine["QuantConnect.Lean.Engine.Engine<br/>Engine.Run()"]
        Config["Launcher/config.json"]
        Tests["QuantConnect.Tests.csproj"]
    end

    subgraph "VS Code Debugger (.vscode/launch.json)"
        LaunchLean["Launch LEAN (coreclr)<br/>preLaunchTask: build"]
        RunTests["Run Tests (coreclr)<br/>dotnet test"]
        AttachPy["Attach to Python<br/>port: 5678 (debugpy)"]
    end

    LaunchLean -->|"--config"| Config
    LaunchLean --> LauncherDll
    LauncherDll --> Engine
    RunTests --> Tests
    AttachPy -.->|debugpy protocol| LauncherDll
```
*(Diagram 2: Bridging VS Code Debug Configurations to LEAN Engine Code Entities (`QuantConnect.Lean.Launcher.dll`, `Engine.Run()`, `QuantConnect.Tests.csproj`))*

**Steps to Debug C#:**
1. Set breakpoints in `.cs` files (e.g., inside `QCAlgorithm.Initialize()`). [.vscode/readme.md:118-120]()
2. Select "Launch LEAN" in the Run and Debug panel. [.vscode/readme.md:120]()
3. Press `F5`. VS Code triggers the `build` task (`dotnet build`) and launches `QuantConnect.Lean.Launcher.dll`. [.vscode/launch.json:19-28](), [.vscode/readme.md:118-120]()

### Python Debugging

Python debugging requires enabling the `DebugPy` debugging method in configuration so that LEAN pauses upon initialization and awaits a debugger attachment on port `5678`. [.vscode/readme.md:130-137]()

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Launcher as QuantConnect.Lean.Launcher.dll
    participant DebugPy as debugpy (Port 5678)
    participant PythonWrapper as AlgorithmPythonWrapper

    Dev->>Launcher: F5 ("Launch LEAN")
    Note over Launcher: config.json:<br/>"debugging": true<br/>"debugging-method": "DebugPy"
    Launcher->>DebugPy: Initialize debugpy listener
    DebugPy-->>Launcher: Waiting for debugger connection on 5678
    Note right of Launcher: Logs: "Waiting for debugger..."
    Dev->>Launcher: Start "Attach to Python"
    Launcher->>DebugPy: Socket connection established
    DebugPy->>PythonWrapper: Attach and breakpoint sync
    PythonWrapper->>Dev: Hit Python Algorithm Breakpoints
```

**Configuration requirements in `Launcher/config.json`:**
```json
"debugging": true,
"debugging-method": "DebugPy",
```
[.vscode/readme.md:134-135]()

**Workflow:**
1. Set breakpoints in your `.py` algorithm file. [.vscode/readme.md:144]()
2. Start LEAN using the **Launch LEAN** configuration (`F5`). [.vscode/readme.md:145]()
3. Once the console outputs that it is waiting for the debugger, select and run the **Attach to Python** launch configuration. [.vscode/readme.md:145-146]()

**Sources:** [.vscode/readme.md:124-151](), [.vscode/launch.json:19-63]()

## LEAN CLI Usage

The LEAN CLI is the primary command-line tool for interacting with the engine and managing local projects without manually managing container lifecycles. [readme.md:59-62]()

| Command | Description | Source Reference |
|---------|-------------|------------------|
| `lean project-create` | Scaffolds a new project containing starter code. | [readme.md:76-77]() |
| `lean research` | Runs a local Jupyter Lab environment using Docker. | [readme.md:82-83]() |
| `lean backtest` | Backtests a project locally using Docker container images. | [readme.md:88-89]() |
| `lean optimize` | Optimizes a project locally using Docker parameter sweeps. | [readme.md:94-95]() |
| `lean live` | Starts live trading a project locally using Docker. | [readme.md:100-101]() |

**Sources:** [readme.md:59-103]()

## Research Environment Setup

Local research allows prototyping algorithms using the `QuantBook` API inside Jupyter notebooks. [Research/readme.md:60-69]()

**Steps:**
1. Install prerequisites: `pip install jupyterlab quantconnect clr-loader`. [Research/readme.md:33-44]()
2. Build the LEAN solution at least once using `dotnet build`. [Research/readme.md:30]()
3. Navigate to `Lean/Launcher/bin/Debug` and execute `jupyter lab`. [Research/readme.md:48-49]()
4. In your notebooks, load the initialization scripts:
   - **C# Notebook**: `#load "../Initialize.csx"` [Research/readme.md:58]()
   - **Python Notebook**: `%run "start.py"` [Research/readme.md:67]()

The `Initialize.csx` script dynamically loads all `QuantConnect.*.dll` assemblies into the C# interactive kernel context. [Research/Initialize.csx:11-25]()

**Sources:** [Research/readme.md:1-108](), [Research/Initialize.csx:1-25]()

---

# Page: Python Environment Setup

# Python Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/api-tests.yml](.github/workflows/api-tests.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/gh-actions.yml](.github/workflows/gh-actions.yml)
- [.github/workflows/rebase-org-branches.yml](.github/workflows/rebase-org-branches.yml)
- [.github/workflows/regression-tests.yml](.github/workflows/regression-tests.yml)
- [.github/workflows/report-generator.yml](.github/workflows/report-generator.yml)
- [.github/workflows/research-regression-tests.yml](.github/workflows/research-regression-tests.yml)
- [.github/workflows/syntax-tests.yml](.github/workflows/syntax-tests.yml)
- [.github/workflows/virtual-environments.yml](.github/workflows/virtual-environments.yml)
- [Brokerages/DefaultConnectionHandler.cs](Brokerages/DefaultConnectionHandler.cs)
- [Brokerages/IConnectionHandler.cs](Brokerages/IConnectionHandler.cs)
- [Common/Brokerages/BrokerageName.cs](Common/Brokerages/BrokerageName.cs)
- [Common/Brokerages/IBrokerageModel.cs](Common/Brokerages/IBrokerageModel.cs)
- [Common/Interfaces/IJobQueueHandler.cs](Common/Interfaces/IJobQueueHandler.cs)
- [Common/Isolator.cs](Common/Isolator.cs)
- [Common/IsolatorLimitResult.cs](Common/IsolatorLimitResult.cs)
- [Common/OS.cs](Common/OS.cs)
- [Common/Python/PythonConsolidator.cs](Common/Python/PythonConsolidator.cs)
- [Common/Python/PythonInitializer.cs](Common/Python/PythonInitializer.cs)
- [Common/Util/WorkerThread.cs](Common/Util/WorkerThread.cs)
- [DockerfileJupyter](DockerfileJupyter)
- [DockerfileLeanFoundation](DockerfileLeanFoundation)
- [DockerfileLeanFoundationARM](DockerfileLeanFoundationARM)
- [Engine/LeanEngineAlgorithmHandlers.cs](Engine/LeanEngineAlgorithmHandlers.cs)
- [Engine/LeanEngineSystemHandlers.cs](Engine/LeanEngineSystemHandlers.cs)
- [Launcher/Program.cs](Launcher/Program.cs)
- [Launcher/QuantConnect.Lean.Launcher.csproj](Launcher/QuantConnect.Lean.Launcher.csproj)
- [Launcher/config.json](Launcher/config.json)
- [Tests/AlgorithmFactory/LoaderTests.cs](Tests/AlgorithmFactory/LoaderTests.cs)
- [Tests/Common/BrokerageNameTests.cs](Tests/Common/BrokerageNameTests.cs)
- [Tests/Common/IsolatorTests.cs](Tests/Common/IsolatorTests.cs)
- [Tests/Common/OSTests.cs](Tests/Common/OSTests.cs)
- [Tests/Optimizer/Models.cs](Tests/Optimizer/Models.cs)
- [Tests/Python/PythonPackagesTests.cs](Tests/Python/PythonPackagesTests.cs)
- [Tests/RegressionTestMessageHandler.cs](Tests/RegressionTestMessageHandler.cs)
- [Tests/TestData/stock_prices.csv](Tests/TestData/stock_prices.csv)
- [compare_benchmarks.py](compare_benchmarks.py)
- [find_datasource_repos.py](find_datasource_repos.py)
- [mypy.ini](mypy.ini)
- [rebase_organization_branches.sh](rebase_organization_branches.sh)
- [run_benchmarks.py](run_benchmarks.py)
- [run_syntax_check.py](run_syntax_check.py)

</details>



This document covers the setup and configuration of the Python runtime environment for the LEAN Algorithmic Trading Engine. It details Python version requirements, the ecosystem of pre-installed packages, virtual environment activation logic, `PYTHONNET_PYDLL` configuration, and debugging methods.

---

## Purpose and Overview

LEAN provides first-class Python support through **Python.NET**, enabling algorithm development in Python while leveraging the high-performance C# engine. The environment is designed to be consistent across local development, Docker containers, and the QuantConnect cloud.

**Key Components:**
- **Python 3.11**: The standardized runtime version.
- **Python.NET**: The bridge facilitating C# and Python interoperability.
- **Miniconda**: Used for environment and package management in Linux/Docker.
- **Debugpy/PTVSD/PDB**: Protocols for remote and local debugging.

**Sources:** [DockerfileLeanFoundation:27-31](), [Launcher/config.json:27-29]()

---

## Python Version and Environment Variables

LEAN relies on setting the `PYTHONNET_PYDLL` environment variable to locate the specific Python dynamic library (DLL/SO/DYLIB) to load via Python.NET [DockerfileLeanFoundation:27-27]().

### Environment Mapping

```mermaid
graph TD
    subgraph "OS Environment"
        ENV["Environment Variables"]
        PYDLL_VAR["PYTHONNET_PYDLL"]
        PATH_VAR["PATH"]
    end

    subgraph "Python Runtime"
        LIB["libpython3.11.so / .dll"]
        CONDA["Miniconda3 / opt/miniconda3"]
    end

    subgraph "LEAN Code Entities"
        PY_INIT["PythonInitializer.cs"]
    end

    PYDLL_VAR -- "Points to" --> LIB
    PATH_VAR -- "Includes" --> CONDA
    PY_INIT -- "Reads" --> PYDLL_VAR
```

**Platform-specific Library Paths:**
- **Linux (Docker/Ubuntu)**: `/opt/miniconda3/lib/libpython3.11.so` [DockerfileLeanFoundation:27-27]()
- **Windows**: `python311.dll` via Conda/System paths.

**Sources:** [DockerfileLeanFoundation:27-35](), [Launcher/Program.cs:78-80]()

---

## Installation and Setup

### Docker (Foundation Images)
The `quantconnect/lean:foundation` and `quantconnect/lean:foundation-arm` images provide the reference OS and package environment. They use `phusion/baseimage:jammy-1.0.1` and install Miniconda3 [DockerfileLeanFoundation:8-33](), [DockerfileLeanFoundationARM:5-30]().

**Key Configuration in Dockerfile:**
- **Python**: Miniconda3-py311 [DockerfileLeanFoundation:30-33]()
- **PIP Timeout**: Set to 120 seconds to prevent read timeouts during large package installations [DockerfileLeanFoundation:44-44]()
- **Java**: JDK 17 is installed to support libraries like `h2o` [DockerfileLeanFoundation:38-41]()

**Sources:** [DockerfileLeanFoundation:8-44](), [DockerfileLeanFoundationARM:5-40]()

---

## Python Package Ecosystem

LEAN includes over 200 pre-installed packages for data science, machine learning, and quantitative finance [DockerfileLeanFoundation:47-177]().

### Package Categories and Key Versions

| Category | Packages |
|----------|----------|
| **Data Science** | `pandas==2.3.3`, `numpy==1.26.4`, `scipy==1.13.1`, `xarray==2025.12.0` [DockerfileLeanFoundation:49-61]() |
| **Machine Learning** | `scikit-learn==1.6.1`, `tensorflow==2.19.1`, `torch==2.8.0`, `keras==3.13.0` [DockerfileLeanFoundation:66-144]() |
| **Quant/Finance** | `QuantLib==1.40`, `pyportfolioopt==1.5.6`, `arch==8.0.0`, `prophet==1.2.1` [DockerfileLeanFoundation:88-143]() |
| **Optimization** | `cvxpy==1.7.5`, `optuna==4.6.0`, `PuLP==3.3.0` [DockerfileLeanFoundation:77-122]() |

**Sources:** [DockerfileLeanFoundation:47-177](), [DockerfileLeanFoundationARM:48-168]()

### Validation via PythonPackagesTests
The codebase includes comprehensive test suites like `PythonPackagesTests.cs` and `.github/workflows/virtual-environments.yml` to ensure these packages load and function within the LEAN C# environment.

- **Tinygrad**: Validates `Tensor` operations with `numpy` [Tests/Python/PythonPackagesTests.cs:27-38]()
- **Cvxportfolio**: Validates optimization strategy definitions [Tests/Python/PythonPackagesTests.cs:114-127]()

**Sources:** [Tests/Python/PythonPackagesTests.cs:24-127](), [.github/workflows/virtual-environments.yml:24-111]()

---

## Virtual Environment Activation

LEAN supports Python virtual environments (`venv`) invoked dynamically from `Launcher/Program.cs` via `PythonInitializer.ActivatePythonVirtualEnvironment()` [Launcher/Program.cs:78-79]().

### Activation Logic Flow

```mermaid
graph TD
    subgraph "LEAN Engine (C#)"
        START["Launcher.Program.Main()"] --> ACTIVATE["PythonInitializer.ActivatePythonVirtualEnvironment()"]
        ACTIVATE --> CONFIG["Read pyvenv.cfg"]
        SYS_SITE["Check include-system-site-packages"]
    end

    subgraph "Python Interop (Python.NET)"
        PY_PREFIX["Set sys.prefix & sys.exec_prefix"]
        PY_SITE["Call site.main()"]
        PY_PATH["Update sys.path"]
    end

    CONFIG --> SYS_SITE
    SYS_SITE -- "False" --> NO_SITE["SetNoSiteFlag()"]
    SYS_SITE -- "True" --> PY_PREFIX
    NO_SITE --> PY_PREFIX
    PY_PREFIX --> PY_SITE
    PY_SITE --> PY_PATH
```

**Implementation Details:**
- The engine reads `pyvenv.cfg` to determine if system site packages should be included [Common/Python/PythonInitializer.cs]()
- It dynamically updates `sys.prefix` and `sys.exec_prefix` to point to the virtual environment root.
- It re-initializes the `site` module to ensure the venv's `site-packages` are prioritized in `sys.path`.

**Sources:** [Launcher/Program.cs:78-80](), [Common/Python/PythonInitializer.cs]()

---

## Debugging Methods

LEAN supports several debugging protocols configured via `Launcher/config.json` [Launcher/config.json:27-29]().

### Debugging Configuration
To enable debugging, the configuration must specify:
- `"debugging": true` [Launcher/config.json:28-28]()
- `"debugging-method": "DebugPy"` (or `PTVSD`, `LocalCmdline`, `PyCharm`) [Launcher/config.json:29-29]()

### Supported Debuggers
1. **DebugPy (Recommended)**: Uses port 5678. The engine waits for a debugger to attach before starting the algorithm.
2. **PTVSD**: Legacy Visual Studio debugger support.
3. **PyCharm**: Connects to a remote debug server (typically port 6000).
4. **LocalCmdline**: Uses the standard Python `pdb` module for terminal-based debugging.

**Sources:** [Launcher/config.json:27-29](), [Launcher/Program.cs:47-116]()

---
Sources: [Launcher/config.json:27-29](), [DockerfileLeanFoundation:27-44](), [Launcher/Program.cs:47-116](), [Tests/Python/PythonPackagesTests.cs:24-127]()

---

# Page: Research Environment

# Research Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.vs/readme.md](.vs/readme.md)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/launch_research.sh](.vscode/launch_research.sh)
- [.vscode/readme.md](.vscode/readme.md)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Algorithm.CSharp/Benchmarks/EmptySPXOptionChainBenchmark.cs](Algorithm.CSharp/Benchmarks/EmptySPXOptionChainBenchmark.cs)
- [Algorithm.CSharp/CustomDataTypeHistoryAlgorithm.cs](Algorithm.CSharp/CustomDataTypeHistoryAlgorithm.cs)
- [Algorithm.CSharp/OptionAssignmentStatisticsRegressionAlgorithm.cs](Algorithm.CSharp/OptionAssignmentStatisticsRegressionAlgorithm.cs)
- [Algorithm.Python/Benchmarks/EmptySPXOptionChainBenchmark.py](Algorithm.Python/Benchmarks/EmptySPXOptionChainBenchmark.py)
- [Algorithm.Python/CustomDataTypeHistoryAlgorithm.py](Algorithm.Python/CustomDataTypeHistoryAlgorithm.py)
- [Algorithm.Python/readme.md](Algorithm.Python/readme.md)
- [Common/Interfaces/IObjectStore.cs](Common/Interfaces/IObjectStore.cs)
- [Common/Packets/AlgorithmNodePacket.cs](Common/Packets/AlgorithmNodePacket.cs)
- [Common/Packets/Controls.cs](Common/Packets/Controls.cs)
- [Common/Packets/LiveNodePacket.cs](Common/Packets/LiveNodePacket.cs)
- [Common/Storage/ObjectStore.cs](Common/Storage/ObjectStore.cs)
- [Common/Util/Composer.cs](Common/Util/Composer.cs)
- [Common/Util/RateGate.cs](Common/Util/RateGate.cs)
- [Common/Util/StreamReaderExtensions.cs](Common/Util/StreamReaderExtensions.cs)
- [Engine/DataFeeds/CompositeTimeProvider.cs](Engine/DataFeeds/CompositeTimeProvider.cs)
- [Engine/DataFeeds/Enumerators/NewDataAvailableEventArgs.cs](Engine/DataFeeds/Enumerators/NewDataAvailableEventArgs.cs)
- [Engine/DataFeeds/Enumerators/ScannableEnumerator.cs](Engine/DataFeeds/Enumerators/ScannableEnumerator.cs)
- [Engine/Initializer.cs](Engine/Initializer.cs)
- [Engine/Storage/LocalObjectStore.cs](Engine/Storage/LocalObjectStore.cs)
- [Queues/JobQueue.cs](Queues/JobQueue.cs)
- [Research/BasicCSharpQuantBookTemplate.ipynb](Research/BasicCSharpQuantBookTemplate.ipynb)
- [Research/BasicQuantBookTemplate.ipynb](Research/BasicQuantBookTemplate.ipynb)
- [Research/FutureHistory.cs](Research/FutureHistory.cs)
- [Research/Initialize.csx](Research/Initialize.csx)
- [Research/KitchenSinkCSharpQuantBookTemplate.ipynb](Research/KitchenSinkCSharpQuantBookTemplate.ipynb)
- [Research/KitchenSinkQuantBookTemplate.ipynb](Research/KitchenSinkQuantBookTemplate.ipynb)
- [Research/OptionHistory.cs](Research/OptionHistory.cs)
- [Research/QuantBook.cs](Research/QuantBook.cs)
- [Research/QuantConnect.csx](Research/QuantConnect.csx)
- [Research/readme.md](Research/readme.md)
- [Research/start.py](Research/start.py)
- [Tests/AssemblyInitialize.cs](Tests/AssemblyInitialize.cs)
- [Tests/Common/Data/UniverseSelection/UserDefinedUniverseTests.cs](Tests/Common/Data/UniverseSelection/UserDefinedUniverseTests.cs)
- [Tests/Common/Python/PythonInitializerTests.cs](Tests/Common/Python/PythonInitializerTests.cs)
- [Tests/Common/Storage/LocalObjectStoreTests.cs](Tests/Common/Storage/LocalObjectStoreTests.cs)
- [Tests/Common/Util/ComposerTests.cs](Tests/Common/Util/ComposerTests.cs)
- [Tests/Common/Util/RateGateTests.cs](Tests/Common/Util/RateGateTests.cs)
- [Tests/Common/Util/StreamReaderExtensionsPerformanceTests.cs](Tests/Common/Util/StreamReaderExtensionsPerformanceTests.cs)
- [Tests/Common/Util/StreamReaderExtensionsTests.cs](Tests/Common/Util/StreamReaderExtensionsTests.cs)
- [Tests/Engine/DataFeeds/CompositeTimeProviderTests.cs](Tests/Engine/DataFeeds/CompositeTimeProviderTests.cs)
- [Tests/Research/QuantBookFundamentalTests.cs](Tests/Research/QuantBookFundamentalTests.cs)
- [Tests/Research/QuantBookHistoryTests.cs](Tests/Research/QuantBookHistoryTests.cs)
- [Tests/Research/QuantBookIndicatorsTests.cs](Tests/Research/QuantBookIndicatorsTests.cs)
- [Tests/Research/RegressionScripts/Test_QuantBookIndicator.py](Tests/Research/RegressionScripts/Test_QuantBookIndicator.py)
- [Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchCSharp.ipynb](Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchCSharp.ipynb)
- [Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.cs](Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.cs)
- [Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.ipynb](Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.ipynb)
- [Tests/Research/StartTests.cs](Tests/Research/StartTests.cs)
- [Tests/ResearchRegressionTests.cs](Tests/ResearchRegressionTests.cs)
- [Tests/TestProcess.cs](Tests/TestProcess.cs)
- [readme.md](readme.md)

</details>



The Research Environment provides a comprehensive platform for quantitative financial analysis, data exploration, and algorithm prototyping within the LEAN engine. Centered around the `QuantBook` class [Research/QuantBook.cs:48-49]() and Jupyter notebook integration [Research/QuantBook.cs:55-85](), this environment allows quantitative developers to access historical data, execute technical indicators, and validate trading concepts interactively before deploying them to backtesting or live execution environments.

## QuantBook Core Architecture

The `QuantBook` class inherits from `QCAlgorithm` [Research/QuantBook.cs:48-49]() and serves as the primary entry point for research activities. It bypasses the standard real-time and streaming execution loops of LEAN, configuring itself specifically for on-demand history queries, fundamental data access, and data science tooling integration (such as pandas DataFrames).

Title: QuantBook Component Relationship
```mermaid
graph TB
    subgraph "Research Environment"
        QuantBook["QuantBook"]
        SubscriptionDataReaderHistoryProvider["SubscriptionDataReaderHistoryProvider"]
        LocalObjectStore["LocalObjectStore"]
        SubscriptionManager["SubscriptionManager"]
    end
    
    subgraph "Data Infrastructure"
        ZipDataCacheProvider["ZipDataCacheProvider"]
        DefaultDataProvider["DefaultDataProvider"]
        SymbolPropertiesDatabase["SymbolPropertiesDatabase"]
    end
    
    subgraph "Python Interop"
        PythonEngine["PythonEngine"]
        PandasConverter["PandasConverter"]
        IPython["IPython"]
    end
    
    QuantBook --> SubscriptionDataReaderHistoryProvider
    QuantBook --> LocalObjectStore
    QuantBook --> SubscriptionManager
    QuantBook --> PandasConverter
    
    SubscriptionDataReaderHistoryProvider --> ZipDataCacheProvider
    ZipDataCacheProvider --> DefaultDataProvider
    QuantBook --> SymbolPropertiesDatabase
    
    IPython --> PythonEngine
    PythonEngine --> QuantBook
```
Sources: [Research/QuantBook.cs:48-49](), [Research/QuantBook.cs:91-170](), [Queues/JobQueue.cs:43-44]()

When initialized, `QuantBook` instantiates system and algorithm handlers in research mode, setting up persistence through `LocalObjectStore` [Research/QuantBook.cs:156-165]() and event scheduling via `RealTimeHandler` [Research/QuantBook.cs:149-152]().

Sources: [Research/QuantBook.cs:48-165]()

## Environment Configuration and Detection

The research environment automatically detects whether it is executing inside a Python-based Jupyter notebook or a .NET Interactive session.

Title: Environment Detection Logic
```mermaid
graph TD
    subgraph "Static Constructor"
        PythonEngineInitialize["PythonEngine.Initialize()"] --> TryImportIPython["Import IPython"]
        TryImportIPython --> CheckIPython["IsPythonNotebook"]
        CheckIPython --> SetFlag["_isPythonNotebook"]
    end
    
    subgraph "Instance Constructor"
        SetFlag --> ImportPandas["Py.Import('pandas')"]
        ImportPandas --> GetNewYorkTime["DateTime.UtcNow.ConvertFromUtc"]
        GetNewYorkTime --> SetStartDate["SetStartDate"]
        SetStartDate --> ComposerReset["Composer.Instance.Reset"]
    end
```
Sources: [Research/QuantBook.cs:55-122]()

**Key Initialization Flow:**
- **Kernel Detection**: The static constructor executes a snippet via `PythonEngine` to inspect `IPython.get_ipython()` and set `_isPythonNotebook` [Research/QuantBook.cs:55-85]().
- **Time Thresholding**: The algorithm start time is configured relative to New York time, rolling back one day if executed before a configured hour threshold (defaulting to 9 AM) [Research/QuantBook.cs:100-114]().
- **Dependency Resolution**: LEAN resets its composition container via `Composer.Instance.Reset()` to load engine plugins and configuration handlers [Research/QuantBook.cs:120-122]().

Sources: [Research/QuantBook.cs:55-127]()

## Historical Data and Analysis

`QuantBook` provides extensive history request APIs across all asset classes, returning structured collections or pandas DataFrames when running inside Python notebooks.

| Method | Purpose | Source |
| :--- | :--- | :--- |
| `History(symbols, period, resolution)` | Retrieves standard OHLCV price history bars for multiple securities. | [Research/QuantBook.cs:338-342]() |
| `GetFundamental(symbols, selector, start, end)` | Accesses Morningstar fundamental data for equity universes. | [Research/QuantBook.cs:261-266]() |
| `OptionHistory(symbol, start, end)` | Retrieves option chain data, contracts, and underlying quotes. | [Research/QuantBook.cs:384-389]() |
| `FutureHistory(symbol, start, end)` | Retrieves futures chain data across multiple contract expirations. | [Research/QuantBook.cs:486-491]() |

Sources: [Research/QuantBook.cs:261-512]()

Data requests flow through `SubscriptionDataReaderHistoryProvider` [Queues/JobQueue.cs:43-44](), pulling compressed files via `ZipDataCacheProvider` and formatting outputs using `PandasConverter` [Research/QuantBook.cs:116-117]().

Sources: [Research/QuantBook.cs:116-117](), [Queues/JobQueue.cs:43-44]()

## Data Persistence: LocalObjectStore

The `LocalObjectStore` implementation of `IObjectStore` provides persistent key-value storage for research artifacts, model weights, and intermediate calculation results.

Title: ObjectStore Implementation Detail
```mermaid
graph LR
    subgraph "LocalObjectStore"
        Initialize["Initialize"]
        SaveBytes["SaveBytes"]
        ReadBytes["ReadBytes"]
        Persist["Persist"]
    end
    
    subgraph "FileSystem"
        DefaultObjectStore["DefaultObjectStore Path"]
        PhysicalFiles["Physical Files"]
    end
    
    SaveBytes --> SetDirty["_isDirty = true"]
    SetDirty --> PersistenceTimer["_persistenceTimer"]
    PersistenceTimer --> Persist
    Persist --> PhysicalFiles
    ReadBytes --> PhysicalFiles
    Initialize --> DefaultObjectStore
```
Sources: [Engine/Storage/LocalObjectStore.cs:36-161]()

**Storage Parameters and Controls:**
- **Limits**: Controlled via `Controls.StorageLimit` (default 10GB) and `Controls.StorageFileCount` (default 10,000 files) [Common/Packets/Controls.cs:151-152]().
- **Access Control**: Validates `StoragePermissions` for read, write, and delete operations before accessing disk [Engine/Storage/LocalObjectStore.cs:53-66]().
- **Persistence Mode**: Background persistence utilizes a `Timer` governed by `PersistenceIntervalSeconds`, or forces synchronous writes if set to non-positive values [Engine/Storage/LocalObjectStore.cs:155-158]().

Sources: [Common/Packets/Controls.cs:108-158](), [Engine/Storage/LocalObjectStore.cs:36-161]()

## Prototyping Workflow

The end-to-end research workflow integrates CLI commands, interactive kernels, and migration paths to backtests:
1. **Environment Setup**: Launch JupyterLab locally using the LEAN CLI command `lean research` [readme.md:79-83]().
2. **Initialization**: Instantiate `QuantBook` in a notebook cell to bootstrap historical providers and data caching layers [Research/QuantBook.cs:91-100]().
3. **Exploration**: Query historical series and compute technical indicators using `IndicatorHistory` [Research/QuantBook.cs:540-545]().
4. **Transition**: Translate validated research logic into a production `QCAlgorithm` implementation for local or cloud backtesting [readme.md:85-89]().

Sources: [readme.md:79-89](), [Research/QuantBook.cs:91-100](), [Research/QuantBook.cs:540-545]()

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Common/Securities/FutureOption/FuturesOptionsMarginModel.cs](Common/Securities/FutureOption/FuturesOptionsMarginModel.cs)
- [Common/Util/ChartPointJsonConverter.cs](Common/Util/ChartPointJsonConverter.cs)
- [Configuration/ReportArgumentParser.cs](Configuration/ReportArgumentParser.cs)
- [Report/Crisis.cs](Report/Crisis.cs)
- [Report/CrisisEvent.cs](Report/CrisisEvent.cs)
- [Report/DeedleUtil.cs](Report/DeedleUtil.cs)
- [Report/DrawdownCollection.cs](Report/DrawdownCollection.cs)
- [Report/DrawdownPeriod.cs](Report/DrawdownPeriod.cs)
- [Report/Metrics.cs](Report/Metrics.cs)
- [Report/NullResultValueTypeJsonConverter.cs](Report/NullResultValueTypeJsonConverter.cs)
- [Report/OrderTypeNormalizingJsonConverter.cs](Report/OrderTypeNormalizingJsonConverter.cs)
- [Report/PointInTimePortfolio.cs](Report/PointInTimePortfolio.cs)
- [Report/PortfolioLooper/PortfolioLooper.cs](Report/PortfolioLooper/PortfolioLooper.cs)
- [Report/PortfolioLooper/PortfolioLooperAlgorithm.cs](Report/PortfolioLooper/PortfolioLooperAlgorithm.cs)
- [Report/Program.cs](Report/Program.cs)
- [Report/Report.cs](Report/Report.cs)
- [Report/ReportChartTests.py](Report/ReportChartTests.py)
- [Report/ReportCharts.py](Report/ReportCharts.py)
- [Report/ReportElements/AnnualReturnsReportElement.cs](Report/ReportElements/AnnualReturnsReportElement.cs)
- [Report/ReportElements/AssetAllocationReportElement.cs](Report/ReportElements/AssetAllocationReportElement.cs)
- [Report/ReportElements/ChartReportElement.cs](Report/ReportElements/ChartReportElement.cs)
- [Report/ReportElements/CrisisReportElement.cs](Report/ReportElements/CrisisReportElement.cs)
- [Report/ReportElements/CumulativeReturnsReportElement.cs](Report/ReportElements/CumulativeReturnsReportElement.cs)
- [Report/ReportElements/DailyReturnsReportElement.cs](Report/ReportElements/DailyReturnsReportElement.cs)
- [Report/ReportElements/DrawdownReportElement.cs](Report/ReportElements/DrawdownReportElement.cs)
- [Report/ReportElements/EstimatedCapacityReportElement.cs](Report/ReportElements/EstimatedCapacityReportElement.cs)
- [Report/ReportElements/ExposureReportElement.cs](Report/ReportElements/ExposureReportElement.cs)
- [Report/ReportElements/LeverageUtilizationReportElement.cs](Report/ReportElements/LeverageUtilizationReportElement.cs)
- [Report/ReportElements/MonthlyReturnsReportElement.cs](Report/ReportElements/MonthlyReturnsReportElement.cs)
- [Report/ReportElements/ParametersReportElement.cs](Report/ReportElements/ParametersReportElement.cs)
- [Report/ReportElements/ReturnsPerTradeReportElement.cs](Report/ReportElements/ReturnsPerTradeReportElement.cs)
- [Report/ReportElements/RollingPortfolioBetaReportElement.cs](Report/ReportElements/RollingPortfolioBetaReportElement.cs)
- [Report/ReportElements/RollingSharpeReportElement.cs](Report/ReportElements/RollingSharpeReportElement.cs)
- [Report/ReportElements/RuntimeDaysReportElement.cs](Report/ReportElements/RuntimeDaysReportElement.cs)
- [Report/ReportKey.cs](Report/ReportKey.cs)
- [Report/ResultsUtil.cs](Report/ResultsUtil.cs)
- [Report/Rolling.cs](Report/Rolling.cs)
- [Report/css/report.css](Report/css/report.css)
- [Report/template.html](Report/template.html)
- [Tests/Common/Securities/FutureOptionMarginBuyingPowerModelTests.cs](Tests/Common/Securities/FutureOptionMarginBuyingPowerModelTests.cs)
- [Tests/Report/CalculationTests.cs](Tests/Report/CalculationTests.cs)
- [Tests/Report/PortfolioLooperAlgorithmTests.cs](Tests/Report/PortfolioLooperAlgorithmTests.cs)
- [Tests/Report/PortfolioLooperTests.cs](Tests/Report/PortfolioLooperTests.cs)
- [Tests/Report/ReportChartsTest.cs](Tests/Report/ReportChartsTest.cs)
- [Tests/Report/ResultDeserializationTests.cs](Tests/Report/ResultDeserializationTests.cs)
- [Tests/TestData/test_report_data.json](Tests/TestData/test_report_data.json)

</details>



The Report Generation system in LEAN is responsible for creating comprehensive strategy summaries in HTML and PDF formats. It aggregates backtest and live results, calculates performance metrics, and generates visual charts using a combination of C# for data processing and Python for visualization.

## Architecture Overview

The reporting engine operates by ingesting `BacktestResult` and `LiveResult` objects deserialized from JSON output files [Report/Program.cs:70-81](). The core coordination resides in the `QuantConnect.Report.Report` class [Report/Report.cs:34-55]().

### Data Flow

1.  **Input Parsing**: The `QuantConnect.Report.Program` entry point parses command-line arguments via `ReportArgumentParser` and deserializes JSON result files using `NullResultValueTypeJsonConverter` [Report/Program.cs:35-81]().
2.  **Portfolio Replay**: The `QuantConnect.Report.PortfolioLooper` re-processes trade orders to generate a point-in-time equity and holdings history [Report/PortfolioLooper/PortfolioLooper.cs:38-42]().
3.  **Element Calculation**: The `QuantConnect.Report.Report` class instantiates various `IReportElement` objects (e.g., CAGR, Sharpe Ratio, Drawdown) [Report/Report.cs:112-160]().
4.  **Chart Generation**: Python scripts inside `QuantConnect.Report.ReportCharts` are invoked via Python.NET to render Matplotlib charts as base64-encoded images [Report/ReportCharts.py:42-62]().
5.  **Template Rendering**: An HTML template (`template.html`) is populated with calculated statistics and encoded images [Report/Report.cs:57](), [Report/template.html:1-124]().

### System Component Mapping

The following diagram bridges natural language reporting concepts to their concrete C# and Python code entities.

**Reporting Component Map**
```mermaid
graph TD
    subgraph "Data Sources"
        BR["BacktestResult Data"]
        LR["LiveResult Data"]
    end

    subgraph "Core Processing [QuantConnect.Report]"
        R["Report [Report/Report.cs:34]"]
        PL["PortfolioLooper [Report/PortfolioLooper/PortfolioLooper.cs:43]"]
        PLA["PortfolioLooperAlgorithm [Report/PortfolioLooper/PortfolioLooper.cs:60]"]
    end

    subgraph "Visuals & Metrics"
        RE["IReportElement [Report/Report.cs:112]"]
        RC["ReportCharts [Report/ReportCharts.py:42]"]
    end

    subgraph "Output"
        HT["template.html [Report/template.html:1]"]
        PDF["wkhtmltopdf Process [Report/Program.cs:134]"]
    end

    BR -->|"Deserialized"| R
    LR -->|"Deserialized"| R
    R -->|"Replays Trades"| PL
    PL -->|"Manages Portfolio"| PLA
    R -->|"Computes KPIs"| RE
    RE -->|"Renders Figures"| RC
    RC -->|"Embeds Base64"| HT
    R -->|"Compiles HTML"| HT
    HT -->|"Converts Format"| PDF
```
Sources: [Report/Report.cs:34-55](), [Report/PortfolioLooper/PortfolioLooper.cs:38-61](), [Report/ReportCharts.py:42-62](), [Report/Program.cs:70-136]()

---

## PortfolioLooper for Replaying Trades

The `QuantConnect.Report.PortfolioLooper` is a specialized utility that reconstructs the state of a portfolio at any given timestamp by replaying orders through a mock LEAN engine environment [Report/PortfolioLooper/PortfolioLooper.cs:38-42]().

### Implementation Details
*   **`PortfolioLooperAlgorithm`**: A derived `QCAlgorithm` that manages the `SecurityPortfolioManager` and `CashBook` during the replay [Report/PortfolioLooper/PortfolioLooper.cs:60-61]().
*   **History Provider**: Initializes a `SubscriptionDataReaderHistoryProvider` to fetch historical price data required for currency conversions and position valuation [Report/PortfolioLooper/PortfolioLooper.cs:76-81]().
*   **Resolution**: Operates at `Resolution.Hour` by default to balance accuracy and performance for FX and Crypto conversions [Report/PortfolioLooper/PortfolioLooper.cs:48]().
*   **Point-in-Time Portfolios**: Outputs light-weight `PointInTimePortfolio` and `PointInTimeHolding` instances capturing cash, leverage, and active holdings [Report/PointInTimePortfolio.cs:29-80]().

### Portfolio Replay Architecture

The diagram below maps the execution classes involved in replaying orders during report generation.

**PortfolioLooper Execution Flow**
```mermaid
graph TD
    subgraph "Execution Pipeline [QuantConnect.Report]"
        PL["PortfolioLooper [Report/PortfolioLooper/PortfolioLooper.cs:43]"]
        PLA["PortfolioLooperAlgorithm [Report/PortfolioLooper/PortfolioLooper.cs:60]"]
        HP["SubscriptionDataReaderHistoryProvider [Report/PortfolioLooper/PortfolioLooper.cs:76]"]
        DM["DataManager [Report/PortfolioLooper/PortfolioLooper.cs:90]"]
        TX["BacktestingTransactionHandler [Report/PortfolioLooper/PortfolioLooper.cs:117]"]
        RH["BacktestingResultHandler [Report/PortfolioLooper/PortfolioLooper.cs:118]"]
    end

    PL -->|"Instantiates"| PLA
    PL -->|"Sets History Provider"| HP
    PL -->|"Configures Subscriptions"| DM
    PL -->|"Processes Orders"| TX
    PL -->|"Tracks Results"| RH
```
Sources: [Report/PortfolioLooper/PortfolioLooper.cs:38-139]()

---

## ReportElements (Drawdown, Returns, Sharpe)

The report generation framework utilizes a modular "Element" architecture where each summary statistic or chart implements `IReportElement`.

### Core Element Implementations
*   **KPI Metrics**: Classes like `CAGRReportElement`, `SharpeRatioReportElement`, `MaxDrawdownReportElement`, and `TurnoverReportElement` extract and format primary backtest statistics [Report/Report.cs:123-127]().
*   **Returns Analysis**: `DailyReturnsReportElement` resamples equity series into daily percentage changes using Deedle extensions (`ResampleEquivalence`, `PercentChange`) before invoking Python visualization routines [Report/ReportElements/DailyReturnsReportElement.cs:47-77]().
*   **Text & Metadata**: `TextReportElement` handles textual injection tokens such as strategy name, versioning, and description [Report/Report.cs:115-117]().

Sources: [Report/Report.cs:112-160](), [Report/ReportElements/DailyReturnsReportElement.cs:24-78]()

---

## ReportCharts.py

LEAN leverages Python's `matplotlib` library for high-quality financial charting [Report/ReportCharts.py:34](). The `ReportCharts` class inside `ReportCharts.py` provides visualization methods that return base64-encoded image strings [Report/ReportCharts.py:42-62]().

### Key Methods in ReportCharts
*   **`fig_to_base64`**: Saves a Matplotlib figure to disk/buffer, encodes it in base64, and returns a data URI string [Report/ReportCharts.py:56-62]().
*   **`GetReturnsPerTrade`**: Generates a histogram of trade returns for backtest and live results, featuring median markers [Report/ReportCharts.py:64-136]().
*   **`GetCumulativeReturns`**: Plots strategy cumulative returns against a benchmark symbol like `SPY` [Report/ReportCharts.py:138-144]().

**Chart Rendering Workflow**
```mermaid
sequenceDiagram
    participant C# as Report.cs
    participant PyNet as Python.NET
    participant PyScript as ReportCharts.py
    participant Matplotlib as Matplotlib Agg

    C#->>PyNet: Invoke GetCumulativeReturns()
    PyNet->>PyScript: Call ReportCharts.GetCumulativeReturns()
    PyScript->>Matplotlib: Create Figure & Plot Data
    Matplotlib-->>PyScript: Return Figure Object
    PyScript->>PyScript: fig_to_base64()
    PyScript-->>C#: Base64 Data URI String
```
Sources: [Report/ReportCharts.py:42-144](), [Report/Report.cs:175-185]()

---

## HTML Template Rendering and PDF Export

The final report is generated by token replacement against `template.html` [Report/Report.cs:57]().

### Template Token Replacement
The template relies on placeholder tags of the format `{{$KEY-NAME}}`:
*   **Stylesheets**: Injected via `{{$REPORT-STYLESHEET}}` combined with any custom CSS overrides [Report/Report.cs:118](), [Report/template.html:18]().
*   **KPI Tables**: Populated via key mappings in `ReportKey.cs` (e.g., `{{$KPI-SHARPE}}`, `{{$KPI-CAGR}}`) [Report/ReportKey.cs:31-44](), [Report/template.html:56-87]().
*   **Plot Images**: Embedded via base64 data URIs inside `<img>` tags [Report/template.html:99-117]().

### PDF Conversion Workflow
When `report-format` is set to `PDF`, `Program.cs` spawns a headless rendering process using `xvfb-run` and `wkhtmltopdf` to convert the compiled HTML output into a PDF document [Report/Program.cs:127-153]().

Sources: [Report/Program.cs:127-155](), [Report/template.html:1-124](), [Report/ReportKey.cs:1-61]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs](Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesConsolidationAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesConsolidationAlgorithm.cs)
- [Algorithm.CSharp/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.cs](Algorithm.CSharp/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.cs)
- [Algorithm.CSharp/CoarseFineFundamentalRegressionAlgorithm.cs](Algorithm.CSharp/CoarseFineFundamentalRegressionAlgorithm.cs)
- [Algorithm.CSharp/CoarseFundamentalTop3Algorithm.cs](Algorithm.CSharp/CoarseFundamentalTop3Algorithm.cs)
- [Algorithm.CSharp/CompositeAlphaModelFrameworkAlgorithm.cs](Algorithm.CSharp/CompositeAlphaModelFrameworkAlgorithm.cs)
- [Algorithm.CSharp/MeanVarianceOptimizationFrameworkAlgorithm.cs](Algorithm.CSharp/MeanVarianceOptimizationFrameworkAlgorithm.cs)
- [Algorithm.CSharp/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.cs](Algorithm.CSharp/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.cs)
- [Algorithm.CSharp/ScheduledUniverseSelectionModelRegressionAlgorithm.cs](Algorithm.CSharp/ScheduledUniverseSelectionModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/SectorExposureRiskFrameworkAlgorithm.cs](Algorithm.CSharp/SectorExposureRiskFrameworkAlgorithm.cs)
- [Algorithm.CSharp/StandardDeviationExecutionModelRegressionAlgorithm.cs](Algorithm.CSharp/StandardDeviationExecutionModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.cs](Algorithm.CSharp/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.cs)
- [Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.cs](Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.cs)
- [Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.py](Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.py)
- [Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.cs](Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.cs)
- [Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.py](Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.py)
- [Algorithm.Python/BasicTemplateFrameworkAlgorithm.py](Algorithm.Python/BasicTemplateFrameworkAlgorithm.py)
- [Algorithm.Python/ManuallyRemovedConsolidatorsAlgorithm.py](Algorithm.Python/ManuallyRemovedConsolidatorsAlgorithm.py)
- [Algorithm.Python/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.py](Algorithm.Python/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.py)
- [Algorithm.Python/QuantConnect.Algorithm.PythonTools.pyproj](Algorithm.Python/QuantConnect.Algorithm.PythonTools.pyproj)
- [Common/Python/BasePythonWrapper.cs](Common/Python/BasePythonWrapper.cs)
- [Engine/Results/RegressionResultHandler.cs](Engine/Results/RegressionResultHandler.cs)
- [Tests/Algorithm/Framework/Alphas/BasePairsTradingAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/BasePairsTradingAlphaModelTests.cs)
- [Tests/AlgorithmRunner.cs](Tests/AlgorithmRunner.cs)
- [Tests/Python/BasePythonWrapperTests.cs](Tests/Python/BasePythonWrapperTests.cs)
- [Tests/RegressionTests.cs](Tests/RegressionTests.cs)

</details>



The LEAN Testing Framework provides a high-level, automated infrastructure for validating the trading engine's core logic, brokerage integrations, and algorithm performance. With a suite of over 12,000 unit tests and 140+ regression algorithms, it ensures that changes to the codebase do not introduce regressions in mathematical calculations, data processing, or trade execution.

Sources: [Tests/RegressionTests.cs:25-29](), [Tests/AlgorithmRunner.cs:45-58]()

## Testing Ecosystem Overview

The framework is primarily built on **NUnit** and is integrated into the LEAN solution via the `QuantConnect.Tests` project. It spans from low-level unit tests of technical indicators to full-scale backtesting of complex algorithms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["Validate Engine Stability & Correctness"]
    end

    subgraph "Code Entity Space"
        QT["QuantConnect.Tests"]
        RT["RegressionTests.cs"]
        AR["AlgorithmRunner.cs"]
        PP["PythonPackagesTests.cs"]
    end

    Req --> QT
    QT --> RT
    QT --> PP
    RT -- "invokes" --> AR

    style Req fill:none,stroke-dasharray: 5 5
    style AR fill:none,stroke-width:2px
```

Sources: [Tests/RegressionTests.cs:27-32](), [Tests/AlgorithmRunner.cs:45-58]()

---

## Test Architecture

The structural organization of LEAN's testing suite relies on NUnit test fixtures, custom categories, test data management, and automated continuous integration pipelines via GitHub Actions. These architectures ensure that tests can be partitioned, run locally, or distributed across sharded CI/CD workflows.

For detailed information on test project layouts, categories (`TravisExclude`, `RegressionTests`), data setups, and CI/CD pipeline definitions, see [Test Architecture](#9.1).

Sources: [Tests/RegressionTests.cs:27-28]()

---

## Unit Testing

LEAN employs extensive unit testing to verify the mathematical integrity of its over 200 technical indicators, custom data types, and Python interoperability components (`Python.NET`). These tests run independently of full engine execution to validate individual methods and helper structures quickly.

For details on component-level testing organizations, indicator test helpers, and Python package validation suites, see [Unit Testing](#9.2).

Sources: [Tests/Python/BasePythonWrapperTests.cs]()

---

## Regression Testing

Regression testing is the cornerstone of LEAN's stability. It uses the `IRegressionAlgorithmDefinition` interface to define expected outcomes for specific algorithms. When a regression test runs, `AlgorithmRunner` executes the strategy and validates the resulting statistics against expected values defined in the algorithm class using `RegressionResultHandler`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Strat["Algorithm Strategy Expected Outcomes"]
    end

    subgraph "Code Entity Space"
        IRAD["IRegressionAlgorithmDefinition"]
        AR["AlgorithmRunner.cs"]
        RRH["RegressionResultHandler.cs"]
        AM["AlgorithmManager"]
        RT["RegressionTests.cs"]
    end

    Strat --> IRAD
    IRAD --> RT
    RT -- "invokes" --> AR
    AR -- "configures" --> RRH
    AR -- "executes" --> AM
    AM -- "outputs statistics" --> RT

    style Strat fill:none,stroke-dasharray: 5 5
    style RRH fill:none,stroke-width:2px
```

For details on `AlgorithmRunner`, `IRegressionAlgorithmDefinition`, statistics validation, and regression workflows, see [Regression Testing](#9.3).

Sources: [Tests/RegressionTests.cs:30-63](), [Tests/AlgorithmRunner.cs:47-59](), [Engine/Results/RegressionResultHandler.cs:39-64]()

---

# Page: Test Architecture

# Test Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/api-tests.yml](.github/workflows/api-tests.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/gh-actions.yml](.github/workflows/gh-actions.yml)
- [.github/workflows/rebase-org-branches.yml](.github/workflows/rebase-org-branches.yml)
- [.github/workflows/regression-tests.yml](.github/workflows/regression-tests.yml)
- [.github/workflows/report-generator.yml](.github/workflows/report-generator.yml)
- [.github/workflows/research-regression-tests.yml](.github/workflows/research-regression-tests.yml)
- [.github/workflows/syntax-tests.yml](.github/workflows/syntax-tests.yml)
- [.github/workflows/virtual-environments.yml](.github/workflows/virtual-environments.yml)
- [Algorithm.CSharp/CustomDataTypeHistoryAlgorithm.cs](Algorithm.CSharp/CustomDataTypeHistoryAlgorithm.cs)
- [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj](Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj)
- [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj](Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj)
- [Algorithm.Python/CustomDataTypeHistoryAlgorithm.py](Algorithm.Python/CustomDataTypeHistoryAlgorithm.py)
- [Algorithm.Python/QuantConnect.Algorithm.Python.csproj](Algorithm.Python/QuantConnect.Algorithm.Python.csproj)
- [Algorithm/QuantConnect.Algorithm.csproj](Algorithm/QuantConnect.Algorithm.csproj)
- [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj](AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj)
- [Common/Python/PythonConsolidator.cs](Common/Python/PythonConsolidator.cs)
- [Common/QuantConnect.csproj](Common/QuantConnect.csproj)
- [Common/Util/RateGate.cs](Common/Util/RateGate.cs)
- [Common/Util/StreamReaderExtensions.cs](Common/Util/StreamReaderExtensions.cs)
- [DockerfileJupyter](DockerfileJupyter)
- [DockerfileLeanFoundation](DockerfileLeanFoundation)
- [DockerfileLeanFoundationARM](DockerfileLeanFoundationARM)
- [Engine/DataFeeds/CompositeTimeProvider.cs](Engine/DataFeeds/CompositeTimeProvider.cs)
- [Engine/DataFeeds/Enumerators/NewDataAvailableEventArgs.cs](Engine/DataFeeds/Enumerators/NewDataAvailableEventArgs.cs)
- [Engine/DataFeeds/Enumerators/ScannableEnumerator.cs](Engine/DataFeeds/Enumerators/ScannableEnumerator.cs)
- [Engine/Initializer.cs](Engine/Initializer.cs)
- [Engine/QuantConnect.Lean.Engine.csproj](Engine/QuantConnect.Lean.Engine.csproj)
- [Indicators/QuantConnect.Indicators.csproj](Indicators/QuantConnect.Indicators.csproj)
- [Report/QuantConnect.Report.csproj](Report/QuantConnect.Report.csproj)
- [Research/QuantConnect.Research.csproj](Research/QuantConnect.Research.csproj)
- [Research/QuantConnect.csx](Research/QuantConnect.csx)
- [Research/start.py](Research/start.py)
- [Tests/AssemblyInitialize.cs](Tests/AssemblyInitialize.cs)
- [Tests/Common/Data/UniverseSelection/UserDefinedUniverseTests.cs](Tests/Common/Data/UniverseSelection/UserDefinedUniverseTests.cs)
- [Tests/Common/Python/PythonInitializerTests.cs](Tests/Common/Python/PythonInitializerTests.cs)
- [Tests/Common/Util/RateGateTests.cs](Tests/Common/Util/RateGateTests.cs)
- [Tests/Common/Util/StreamReaderExtensionsPerformanceTests.cs](Tests/Common/Util/StreamReaderExtensionsPerformanceTests.cs)
- [Tests/Common/Util/StreamReaderExtensionsTests.cs](Tests/Common/Util/StreamReaderExtensionsTests.cs)
- [Tests/Engine/DataFeeds/CompositeTimeProviderTests.cs](Tests/Engine/DataFeeds/CompositeTimeProviderTests.cs)
- [Tests/Optimizer/Models.cs](Tests/Optimizer/Models.cs)
- [Tests/Python/PythonPackagesTests.cs](Tests/Python/PythonPackagesTests.cs)
- [Tests/QuantConnect.Tests.csproj](Tests/QuantConnect.Tests.csproj)
- [Tests/RegressionTestMessageHandler.cs](Tests/RegressionTestMessageHandler.cs)
- [Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchCSharp.ipynb](Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchCSharp.ipynb)
- [Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.cs](Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.cs)
- [Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.ipynb](Tests/Research/RegressionTemplates/BasicTemplateCustomDataTypeHistoryResearchPython.ipynb)
- [Tests/Research/StartTests.cs](Tests/Research/StartTests.cs)
- [Tests/ResearchRegressionTests.cs](Tests/ResearchRegressionTests.cs)
- [Tests/TestData/stock_prices.csv](Tests/TestData/stock_prices.csv)
- [Tests/TestProcess.cs](Tests/TestProcess.cs)
- [compare_benchmarks.py](compare_benchmarks.py)
- [find_datasource_repos.py](find_datasource_repos.py)
- [mypy.ini](mypy.ini)
- [rebase_organization_branches.sh](rebase_organization_branches.sh)
- [run_benchmarks.py](run_benchmarks.py)
- [run_syntax_check.py](run_syntax_check.py)

</details>



## Purpose and Scope

This document describes the architectural structure of LEAN's testing infrastructure, including the test project organization, testing frameworks, test data management, and CI/CD pipeline configuration. LEAN maintains over 12,000 unit tests and 140+ regression algorithms to ensure system reliability across both C# and Python implementations.

For information about specific unit test implementations, see [Unit Testing](#9.2). For details on regression testing methodology and algorithm validation, see [Regression Testing](#9.3).

---

## Test Project Structure

LEAN's test infrastructure is centralized in the `Tests` project, which references all major LEAN components to enable comprehensive integration testing alongside unit tests.

### Project Configuration

The test project is configured as a .NET 10.0 assembly with NUnit as the testing framework. Key configuration details:

| Property | Value | Location |
|----------|-------|----------|
| **Target Framework** | net10.0 | [Tests/QuantConnect.Tests.csproj:7]() |
| **Assembly Name** | QuantConnect.Tests | [Tests/QuantConnect.Tests.csproj:6]() |
| **Output Path** | bin\\$(Configuration)\\ | [Tests/QuantConnect.Tests.csproj:11]() |
| **Server GC** | Enabled | [Tests/QuantConnect.Tests.csproj:13]() |

The project uses server garbage collection to optimize test execution performance for large test suites [Tests/QuantConnect.Tests.csproj:13]().

### Project Dependencies

```mermaid
graph TB
    Tests["Tests Project<br/>QuantConnect.Tests.csproj"]
    
    subgraph "Core Projects"
        Common["Common<br/>QuantConnect.csproj"]
        Engine["Engine<br/>QuantConnect.Lean.Engine.csproj"]
        Algorithm["Algorithm<br/>QuantConnect.Algorithm.csproj"]
        Indicators["Indicators<br/>QuantConnect.Indicators.csproj"]
    end
    
    subgraph "Algorithm Projects"
        AlgoCSharp["Algorithm.CSharp<br/>QuantConnect.Algorithm.CSharp.csproj"]
        AlgoFramework["Algorithm.Framework<br/>QuantConnect.Algorithm.Framework.csproj"]
        AlgoFactory["AlgorithmFactory<br/>QuantConnect.AlgorithmFactory.csproj"]
    end
    
    subgraph "Infrastructure Projects"
        Api["Api<br/>QuantConnect.Api.csproj"]
        Brokerages["Brokerages<br/>QuantConnect.Brokerages.csproj"]
        Compression["Compression<br/>QuantConnect.Compression.csproj"]
        Config["Configuration<br/>QuantConnect.Configuration.csproj"]
    end
    
    subgraph "Additional Projects"
        Logging["Logging<br/>QuantConnect.Logging.csproj"]
        Messaging["Messaging<br/>QuantConnect.Messaging.csproj"]
        Report["Report<br/>QuantConnect.Report.csproj"]
        ToolBox["ToolBox<br/>QuantConnect.ToolBox.csproj"]
        Research["Research<br/>QuantConnect.Research.csproj"]
    end
    
    Tests --> Common
    Tests --> Engine
    Tests --> Algorithm
    Tests --> Indicators
    Tests --> AlgoCSharp
    Tests --> AlgoFramework
    Tests --> AlgoFactory
    Tests --> Api
    Tests --> Brokerages
    Tests --> Compression
    Tests --> Config
    Tests --> Logging
    Tests --> Messaging
    Tests --> Report
    Tests --> ToolBox
    Tests --> Research
```

**Sources:** [Tests/QuantConnect.Tests.csproj:1-51](), [Engine/QuantConnect.Lean.Engine.csproj:54-64](), [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj:50-54]()

---

## Testing Framework and Infrastructure

### NUnit Framework

LEAN uses NUnit 4.2.2 as its primary testing framework, with the `NUnit3TestAdapter` for test discovery and execution [Tests/QuantConnect.Tests.csproj:46-47]().

```mermaid
graph TB
    subgraph "NUnit Infrastructure"
        NUnit["NUnit 4.2.2<br/>Test Framework"]
        Adapter["NUnit3TestAdapter 4.6.0<br/>Test Discovery & Execution"]
        MSTest["Microsoft.NET.Test.Sdk 16.9.4<br/>Test Platform"]
    end
    
    subgraph "Test Execution"
        DotNetTest["dotnet test<br/>CLI Runner"]
        VSTest["Visual Studio<br/>Test Explorer"]
        CIRunner["CI/CD Runner<br/>GitHub Actions"]
    end
    
    subgraph "NUnit Legacy Aliases"
        ClassicAssert["Assert<br/>NUnit.Framework.Legacy.ClassicAssert"]
        CollectionAssert["CollectionAssert<br/>NUnit.Framework.Legacy.CollectionAssert"]
        StringAssert["StringAssert<br/>NUnit.Framework.Legacy.StringAssert"]
        DirectoryAssert["DirectoryAssert<br/>NUnit.Framework.Legacy.DirectoryAssert"]
        FileAssert["FileAssert<br/>NUnit.Framework.Legacy.FileAssert"]
    end
    
    NUnit --> Adapter
    Adapter --> MSTest
    
    MSTest --> DotNetTest
    MSTest --> VSTest
    MSTest --> CIRunner
    
    NUnit --> ClassicAssert
    NUnit --> CollectionAssert
    NUnit --> StringAssert
    NUnit --> DirectoryAssert
    NUnit --> FileAssert
```

**Key NUnit Configuration:**

The project uses global `using` directives to provide legacy NUnit assertion syntax across all test files:

- `Assert` → `NUnit.Framework.Legacy.ClassicAssert` [Tests/QuantConnect.Tests.csproj:53]()
- `CollectionAssert` → `NUnit.Framework.Legacy.CollectionAssert` [Tests/QuantConnect.Tests.csproj:54]()
- `StringAssert` → `NUnit.Framework.Legacy.StringAssert` [Tests/QuantConnect.Tests.csproj:55]()
- `DirectoryAssert` → `NUnit.Framework.Legacy.DirectoryAssert` [Tests/QuantConnect.Tests.csproj:56]()
- `FileAssert` → `NUnit.Framework.Legacy.FileAssert` [Tests/QuantConnect.Tests.csproj:57]()

**Sources:** [Tests/QuantConnect.Tests.csproj:46-59]()

### Supporting Test Libraries

| Package | Version | Purpose |
|---------|---------|---------|
| **Moq** | 4.16.1 | Mock object framework for isolating dependencies [Tests/QuantConnect.Tests.csproj:42]() |
| **NetMQ** | 4.0.1.6 | Messaging library for testing distributed components [Tests/QuantConnect.Tests.csproj:43]() |
| **Accord** | 3.6.0 | Machine learning framework testing [Tests/QuantConnect.Tests.csproj:35]() |
| **Deedle** | 2.1.0 | Data frame library testing [Tests/QuantConnect.Tests.csproj:39]() |
| **pythonnet** | 2.0.67 | Python.NET bridge testing [Tests/QuantConnect.Tests.csproj:34]() |

**Sources:** [Tests/QuantConnect.Tests.csproj:34-51]()

---

## Test Data Organization

The test project includes extensive test data organized by category and purpose. All test data files are configured with `CopyToOutputDirectory` set to `PreserveNewest` [Tests/QuantConnect.Tests.csproj:62]().

### Test Data Directory Structure

```mermaid
graph TB
    TestData["TestData/"]
    
    subgraph "Market Data"
        Greeks["greeks/<br/>Option pricing validation data"]
        Greeks --> SPY["SPY option contracts<br/>SPY230811C00430000.csv"]
        Greeks --> SPX["SPX option contracts<br/>SPX230811C04300000.csv"]
        
        GreeksIndicator["greeksindicator/<br/>Third-party Greeks validation"]
        GreeksIndicator --> American["american/<br/>third_party_1_greeks.csv"]
    end
    
    subgraph "Indicator Test Data"
        IndicatorFiles["Indicator CSV Files<br/>spy_ema.csv<br/>spy_rsi.csv"]
    end
    
    subgraph "Custom Data"
        CustomFiles["Custom Data Sources<br/>aapl_fine_fundamental.json"]
    end
    
    subgraph "Reference Data"
        SymbolProps["symbol-properties/<br/>symbol-properties-database.csv"]
        MarketHours["dynamic-market-hours/<br/>market-hours-database.json"]
    end
    
    TestData --> Greeks
    TestData --> GreeksIndicator
    TestData --> IndicatorFiles
    TestData --> CustomFiles
    TestData --> SymbolProps
    TestData --> MarketHours
```

### Major Test Data Categories

**Option Greeks Validation Data**:
- SPY option contracts across multiple strikes and expirations [Tests/QuantConnect.Tests.csproj:74-109]()
- SPX option contracts for index option testing [Tests/QuantConnect.Tests.csproj:110-145]()
- Third-party validation data for Greeks indicators [Tests/QuantConnect.Tests.csproj:68-73]()

**Indicator Test Data**:
- Over 100 CSV/TXT files containing expected indicator values [Tests/QuantConnect.Tests.csproj:68-145]()
- Covers 200+ technical indicators (EMA, MACD, Bollinger Bands, RSI, etc.)

**Reference Database Test Data**:
- Symbol properties database variants for testing [Tests/QuantConnect.Tests.csproj:34-145]()
- Market hours database configurations [Tests/QuantConnect.Tests.csproj:34-145]()

**Sources:** [Tests/QuantConnect.Tests.csproj:68-145]()

---

## Python Test Integration

The test project includes extensive Python test files for validating Python.NET integration, Python algorithms, and research functionality.

### Python Test File Organization

```mermaid
graph TB
    PythonTests["Python Test Files"]
    
    subgraph "Regression Algorithms"
        RegressionAlgos["Algorithm.Python/"]
        RegressionAlgos --> TestWrapper["AddAlphaModelAlgorithm.py"]
        RegressionAlgos --> TestCustom["CustomDataTypeHistoryAlgorithm.py"]
        RegressionAlgos --> TestPandas["PandasDataFrameHistoryAlgorithm.py"]
    end
    
    subgraph "Research Tests"
        Research["Research/"]
        Research --> Scripts["RegressionScripts/<br/>Test_QuantBookIndicator.py"]
        Research --> Notebooks["RegressionTemplates/<br/>BasicTemplateResearchPython.ipynb"]
    end
    
    PythonTests --> RegressionAlgos
    PythonTests --> Research
```

**Research Notebook Testing:**
- C# and Python Jupyter notebook templates [Tests/QuantConnect.Tests.csproj:61-63]()
- Regression scripts for `QuantBook` API validation [Tests/QuantConnect.Tests.csproj:61-63]()

**Sources:** [Tests/QuantConnect.Tests.csproj:61-63](), [Algorithm.Python/QuantConnect.Algorithm.Python.csproj:43-123]()

---

## Continuous Integration and Deployment

LEAN's CI/CD architecture uses multiple GitHub Actions workflows to ensure code quality and test coverage.

### CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Source Control"
        GitHub["GitHub Repository<br/>QuantConnect/Lean"]
    end
    
    subgraph "CI/CD Platforms"
        GHActions["GitHub Actions<br/>Workflows"]
    end
    
    subgraph "Build Stage"
        Compile["Build Solution<br/>dotnet build"]
        Restore["Restore Packages<br/>dotnet restore"]
    end
    
    subgraph "Test Execution Stage"
        UnitTests["Unit Tests<br/>dotnet test"]
        RegressionTests["Regression Tests<br/>AlgorithmRunner"]
        PythonPackageTests["Python Package Tests<br/>PythonPackagesTests.cs"]
    end
    
    GitHub --> GHActions
    GHActions --> Restore
    Restore --> Compile
    Compile --> UnitTests
    Compile --> RegressionTests
    Compile --> PythonPackageTests
```

### GitHub Actions Workflow Structure

LEAN employs multiple GitHub Actions workflows:

| Workflow Type | Purpose | File |
|--------------|---------|------|
| **Regression** | Algorithm regression suite validation | `.github/workflows/regression-tests.yml` |
| **API Tests** | Validate API endpoint functionality | `.github/workflows/api-tests.yml` |
| **Research** | Validate QuantBook and research environment | `.github/workflows/research-regression-tests.yml` |
| **Syntax** | Ensure code style and syntax compliance | `.github/workflows/syntax-tests.yml` |
| **Report Generator** | Test the report generation project | `.github/workflows/report-generator.yml` |

**Sources:** [.github/workflows/regression-tests.yml](), [.github/workflows/api-tests.yml](), [.github/workflows/research-regression-tests.yml](), [.github/workflows/syntax-tests.yml](), [.github/workflows/report-generator.yml]()

---

## Test Categories and Organization

### Test Organization Pattern

```mermaid
graph LR
    subgraph "Test Assembly: QuantConnect.Tests"
        direction TB
        UnitTests["Unit Tests<br/>Component isolation"]
        RegressionTests["Regression Tests<br/>AlgorithmRunner.cs"]
        PythonTests["Python Tests<br/>PythonPackagesTests.cs"]
    end
    
    subgraph "Test Namespaces"
        Common["QuantConnect.Tests.Common"]
        Engine["QuantConnect.Tests.Engine"]
        Indicators["QuantConnect.Tests.Indicators"]
    end
    
    UnitTests --> Common
    UnitTests --> Engine
    UnitTests --> Indicators
```

### Test Execution Configuration

The test project supports multiple build configurations:

**Debug Configuration:**
- `DefineConstants`: DEBUG;TRACE [Tests/QuantConnect.Tests.csproj:21]()
- `Optimize`: false [Tests/QuantConnect.Tests.csproj:19]()

**Release Configuration:**
- `DefineConstants`: TRACE [Tests/QuantConnect.Tests.csproj:27]()
- `Optimize`: true [Tests/QuantConnect.Tests.csproj:26]()

**Sources:** [Tests/QuantConnect.Tests.csproj:17-28]()

---

## Python Environment Testing

The test project validates Python environment setup and package availability.

### Python Environment and Foundation

The foundation for Python testing is defined in the Docker environment, which includes:
- **Miniconda**: Python 3.11 environment [DockerfileLeanFoundation:27-35]()
- **Python Packages**: Over 200 packages including `pandas`, `numpy`, `tensorflow`, and `pytorch` [DockerfileLeanFoundation:47-105]()
- **Python.NET**: `QuantConnect.pythonnet` version 2.0.67 [Tests/QuantConnect.Tests.csproj:34]()

**Sources:** [DockerfileLeanFoundation:27-105](), [Tests/QuantConnect.Tests.csproj:34]()

---

## Summary

LEAN's test architecture provides comprehensive coverage through:
- **Centralized Test Project**: Single test assembly (`QuantConnect.Tests`) referencing all LEAN components [Tests/QuantConnect.Tests.csproj:1-16]().
- **NUnit Framework**: Industry-standard testing with NUnit 4.2.2 [Tests/QuantConnect.Tests.csproj:46]().
- **Extensive Test Data**: Over 500 test data files covering indicators, Greeks, and custom data [Tests/QuantConnect.Tests.csproj:68-145]().
- **Python Integration**: Native support for Python algorithm and component testing via `pythonnet` [Tests/QuantConnect.Tests.csproj:34]().
- **Multi-Platform CI/CD**: GitHub Actions for automated validation across various environments.

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj](Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj)
- [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj](Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj)
- [Algorithm.Python/PandasDataFrameHistoryAlgorithm.py](Algorithm.Python/PandasDataFrameHistoryAlgorithm.py)
- [Algorithm.Python/QuantConnect.Algorithm.Python.csproj](Algorithm.Python/QuantConnect.Algorithm.Python.csproj)
- [Algorithm/QuantConnect.Algorithm.csproj](Algorithm/QuantConnect.Algorithm.csproj)
- [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj](AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj)
- [Common/Data/Market/FuturesContract.cs](Common/Data/Market/FuturesContract.cs)
- [Common/Python/PandasConverter.cs](Common/Python/PandasConverter.cs)
- [Common/Python/PandasData.cs](Common/Python/PandasData.cs)
- [Common/QuantConnect.csproj](Common/QuantConnect.csproj)
- [Engine/QuantConnect.Lean.Engine.csproj](Engine/QuantConnect.Lean.Engine.csproj)
- [Indicators/AverageDirectionalIndex.cs](Indicators/AverageDirectionalIndex.cs)
- [Indicators/AverageDirectionalMovementIndexRating.cs](Indicators/AverageDirectionalMovementIndexRating.cs)
- [Indicators/BollingerBands.cs](Indicators/BollingerBands.cs)
- [Indicators/QuantConnect.Indicators.csproj](Indicators/QuantConnect.Indicators.csproj)
- [Indicators/ZigZag.cs](Indicators/ZigZag.cs)
- [Report/QuantConnect.Report.csproj](Report/QuantConnect.Report.csproj)
- [Research/QuantConnect.Research.csproj](Research/QuantConnect.Research.csproj)
- [Tests/Common/Data/Market/FuturesContractTests.cs](Tests/Common/Data/Market/FuturesContractTests.cs)
- [Tests/Common/Data/Market/OptionContractTests.cs](Tests/Common/Data/Market/OptionContractTests.cs)
- [Tests/Indicators/AverageDirectionalIndexTests.cs](Tests/Indicators/AverageDirectionalIndexTests.cs)
- [Tests/Indicators/AverageDirectionalMovementIndexRatingTests.cs](Tests/Indicators/AverageDirectionalMovementIndexRatingTests.cs)
- [Tests/Indicators/BollingerBandsTests.cs](Tests/Indicators/BollingerBandsTests.cs)
- [Tests/Indicators/TestHelper.cs](Tests/Indicators/TestHelper.cs)
- [Tests/Indicators/ZigZagTests.cs](Tests/Indicators/ZigZagTests.cs)
- [Tests/Python/PandasConverterTests.BackwardsCompatibility.cs](Tests/Python/PandasConverterTests.BackwardsCompatibility.cs)
- [Tests/Python/PandasConverterTests.cs](Tests/Python/PandasConverterTests.cs)
- [Tests/QuantConnect.Tests.csproj](Tests/QuantConnect.Tests.csproj)
- [Tests/TestData/spy_atr.txt](Tests/TestData/spy_atr.txt)
- [Tests/TestData/spy_bollinger_bands.txt](Tests/TestData/spy_bollinger_bands.txt)
- [Tests/TestData/spy_with_adx.txt](Tests/TestData/spy_with_adx.txt)
- [Tests/TestData/spy_with_cci.txt](Tests/TestData/spy_with_cci.txt)
- [Tests/TestData/spy_zigzag.csv](Tests/TestData/spy_zigzag.csv)

</details>



## Purpose and Scope

This document details the unit testing infrastructure in LEAN, covering the organization of tests across major subsystems within `Tests/QuantConnect.Tests.csproj`. Unit tests validate individual components, functions, and classes in isolation, ensuring correctness at the lowest level of the system. For integration testing of complete algorithm execution flows, see [Regression Testing](9.3).

Sources: [Tests/QuantConnect.Tests.csproj:1-16]()

---

## Test Project Configuration and Structure

The LEAN test suite is centralized in the `Tests/QuantConnect.Tests.csproj` project. It targets `.NET 10.0` and integrates with NUnit 4.2.2 via the NUnit3TestAdapter.

```xml
<ItemGroup>
  <PackageReference Include="QuantConnect.pythonnet" Version="2.0.67" />
  <PackageReference Include="NUnit" Version="4.2.2" />
  <PackageReference Include="NUnit3TestAdapter" Version="4.6.0" />
  <PackageReference Include="Moq" Version="4.16.1" />
  <PackageReference Include="Newtonsoft.Json" Version="13.0.2" />
  <PackageReference Include="NodaTime" Version="3.0.5" />
</ItemGroup>
```

To maintain legacy assertion compatibility across older test modules, the project globally aliases NUnit's legacy classic assertions:

```xml
<Using Include="NUnit.Framework.Legacy.ClassicAssert" Alias="Assert" />
<Using Include="NUnit.Framework.Legacy.CollectionAssert" Alias="CollectionAssert" />
<Using Include="NUnit.Framework.Legacy.StringAssert" Alias="StringAssert" />
```

Sources: [Tests/QuantConnect.Tests.csproj:7-58]()

---

## Unit Test Organization Across Major Components

Unit tests are organized into directories mirroring the source code structure. Major components have dedicated test fixtures:

```mermaid
graph TD
    subgraph "Code Entity Space"
        QC["QuantConnect.Tests.csproj"]
        IND["QuantConnect.Tests.Indicators"]
        BRK["QuantConnect.Tests.Brokerages"]
        PYT["QuantConnect.Tests.Python"]
        CMD["QuantConnect.Tests.Common"]
    end

    subgraph "Natural Language Space"
        QC -->|"Test Suite Root"| TS["Test Suite"]
        TS -->|"Indicator Accuracy"| IND
        TS -->|"Brokerage Adapters"| BRK
        TS -->|"Python Interop & Pandas"| PYT
        TS -->|"Data Types & Serialization"| CMD
    end
```

Sources: [Tests/QuantConnect.Tests.csproj:1-140]()

---

## Indicator Test Helpers and Calculation Tests

Technical indicators are validated using historical data streams and verification helpers provided in `Tests/Indicators/TestHelper.cs`. These helper methods feed data point sequences into indicator instances and compare computed values against expected benchmark files (e.g., CSV dumps).

```mermaid
graph LR
    subgraph "Indicator Testing Pipeline"
        CSV["spy_with_indicators.txt"]
        TH["TestHelper.TestIndicator"]
        IB["IndicatorBase<IndicatorDataPoint>"]
        ACT["Action<IndicatorBase, double>"]
        
        CSV -->|"GetCsvFileStream"| TH
        TH -->|"Update(date, close)"| IB
        IB -->|"Current.Value"| ACT
        CSV -->|"Expected Value"| ACT
    end
```

**Key Testing Methods in `TestHelper`:**
- `GetDataStream(int count, ...)`: Generates a deterministic stream of `IndicatorDataPoint` objects.
- `TestIndicator(...)`: Reads CSV files containing historical values (e.g., closing prices), feeds them into an indicator instance, and asserts output equivalence against expected target columns.

Sources: [Tests/Indicators/TestHelper.cs:33-95]()

---

## Python Package Validation and Pandas Conversion Tests

LEAN validates C#-Python interoperability and data-frame serialization via specialized test suites such as `PandasConverterTests.cs`.

### Pandas Data Conversion Flow

The `PandasData` class processes collections of LEAN data objects (like `IBaseData` or `Slice`) into structures compatible with `pandas.DataFrame`. Multi-indexing levels adjust dynamically depending on the security type (e.g., 2 levels for Equities, 3 for Futures, and 5 for Options).

```mermaid
graph LR
    subgraph "Code Entity Space"
        BD["IBaseData"]
        PC["PandasConverter.GetDataFrame"]
        PD["PandasData.Add"]
        DF["pandas.DataFrame"]
    end

    subgraph "Natural Language Space"
        BD -->|"Raw Feed"| PC
        PC -->|"Transform"| PD
        PD -->|"Py.Import PandasMapper"| DF
    end
```

**Key Python Testing Classes:**
- `PandasConverterTests`: Verifies that `Slice` and `IBaseData` enumerables transform correctly into Pandas DataFrames, checking index headers (`time`, `symbol`) and row counts [Tests/Python/PandasConverterTests.cs:72-116]().
- `PythonPackagesTests`: Validates the correct linkage and runtime availability of Python environment packages within LEAN.

Sources: [Common/Python/PandasData.cs:33-115](), [Tests/Python/PandasConverterTests.cs:40-116]()

---

## Data Type Tests

Data type unit tests validate serialization, deserialization, cloning, and property mappings for core data classes:
- **`BaseData` Subclasses**: Tests for `TradeBar`, `QuoteBar`, `Tick`, and `OpenInterest` ensure proper handling of high-frequency and bar data.
- **Serialization**: Protobuf and JSON serializers are tested against standard payloads to guarantee compatibility with live feed streams and the Object Store.
- **Custom Data**: Validates custom data parsing from CSV/JSON streams and custom type registration.

Sources: [Tests/QuantConnect.Tests.csproj:33-140]()

---

# Page: Regression Testing

# Regression Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs](Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesConsolidationAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesConsolidationAlgorithm.cs)
- [Algorithm.CSharp/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.cs](Algorithm.CSharp/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.cs)
- [Algorithm.CSharp/CoarseFineFundamentalRegressionAlgorithm.cs](Algorithm.CSharp/CoarseFineFundamentalRegressionAlgorithm.cs)
- [Algorithm.CSharp/CoarseFundamentalTop3Algorithm.cs](Algorithm.CSharp/CoarseFundamentalTop3Algorithm.cs)
- [Algorithm.CSharp/CompositeAlphaModelFrameworkAlgorithm.cs](Algorithm.CSharp/CompositeAlphaModelFrameworkAlgorithm.cs)
- [Algorithm.CSharp/FractionalQuantityRegressionAlgorithm.cs](Algorithm.CSharp/FractionalQuantityRegressionAlgorithm.cs)
- [Algorithm.CSharp/MeanVarianceOptimizationFrameworkAlgorithm.cs](Algorithm.CSharp/MeanVarianceOptimizationFrameworkAlgorithm.cs)
- [Algorithm.CSharp/OptionChainProviderAlgorithm.cs](Algorithm.CSharp/OptionChainProviderAlgorithm.cs)
- [Algorithm.CSharp/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.cs](Algorithm.CSharp/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.cs)
- [Algorithm.CSharp/ScheduledUniverseSelectionModelRegressionAlgorithm.cs](Algorithm.CSharp/ScheduledUniverseSelectionModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/SectorExposureRiskFrameworkAlgorithm.cs](Algorithm.CSharp/SectorExposureRiskFrameworkAlgorithm.cs)
- [Algorithm.CSharp/StandardDeviationExecutionModelRegressionAlgorithm.cs](Algorithm.CSharp/StandardDeviationExecutionModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.cs](Algorithm.CSharp/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.cs)
- [Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.cs](Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.cs)
- [Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.py](Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.py)
- [Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.cs](Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.cs)
- [Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.py](Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.py)
- [Algorithm.Python/BasicTemplateFrameworkAlgorithm.py](Algorithm.Python/BasicTemplateFrameworkAlgorithm.py)
- [Algorithm.Python/FractionalQuantityRegressionAlgorithm.py](Algorithm.Python/FractionalQuantityRegressionAlgorithm.py)
- [Algorithm.Python/FuturesMomentumAlgorithm.py](Algorithm.Python/FuturesMomentumAlgorithm.py)
- [Algorithm.Python/ManuallyRemovedConsolidatorsAlgorithm.py](Algorithm.Python/ManuallyRemovedConsolidatorsAlgorithm.py)
- [Algorithm.Python/MovingAverageCrossAlgorithm.py](Algorithm.Python/MovingAverageCrossAlgorithm.py)
- [Algorithm.Python/OptionChainProviderAlgorithm.py](Algorithm.Python/OptionChainProviderAlgorithm.py)
- [Algorithm.Python/ParameterizedAlgorithm.py](Algorithm.Python/ParameterizedAlgorithm.py)
- [Algorithm.Python/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.py](Algorithm.Python/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.py)
- [Algorithm.Python/QuantConnect.Algorithm.PythonTools.pyproj](Algorithm.Python/QuantConnect.Algorithm.PythonTools.pyproj)
- [Common/Python/BasePythonWrapper.cs](Common/Python/BasePythonWrapper.cs)
- [Engine/Results/RegressionResultHandler.cs](Engine/Results/RegressionResultHandler.cs)
- [Tests/Algorithm/Framework/Alphas/BasePairsTradingAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/BasePairsTradingAlphaModelTests.cs)
- [Tests/AlgorithmRunner.cs](Tests/AlgorithmRunner.cs)
- [Tests/Python/BasePythonWrapperTests.cs](Tests/Python/BasePythonWrapperTests.cs)
- [Tests/RegressionTests.cs](Tests/RegressionTests.cs)

</details>



## Purpose and Scope

This document describes LEAN's regression testing system, which validates end-to-end algorithm behavior by running complete backtests and comparing their results against expected statistics. Regression tests ensure that changes to the LEAN engine do not inadvertently break existing algorithm functionality.

For information about unit testing individual components, see [Unit Testing](#9.2). For general test infrastructure and CI/CD pipelines, see [Test Architecture](#9.1).

Sources: `[Tests/RegressionTests.cs:27-137]()`, `[Tests/AlgorithmRunner.cs:42-46]()`

## Regression Testing Architecture

The regression testing system runs complete algorithms in both C# and Python, validating their final statistics, data point counts, and execution status. Each regression algorithm implements the `IRegressionAlgorithmDefinition` interface, which specifies expected outcomes that are automatically verified.

### System Component Overview

```mermaid
graph TB
    subgraph "Test Discovery"
        RegressionTests["RegressionTests<br/>Tests/RegressionTests.cs"]
        GetParams["GetRegressionTestParameters()<br/>Tests/RegressionTests.cs"]
        TestCaseGen["TestCaseData Generation<br/>Per Algorithm Per Language"]
    end
    
    subgraph "Test Execution"
        AlgoRunner["AlgorithmRunner.RunLocalBacktest()<br/>Tests/AlgorithmRunner.cs"]
        Config["Configuration Setup<br/>QuantConnect.Configuration.Config"]
        Handlers["Special Test Handlers<br/>RegressionResultHandler<br/>Engine/Results/RegressionResultHandler.cs"]
    end
    
    subgraph "Engine Execution"
        Engine["Lean.Engine.Engine"]
        AlgoMgr["AlgorithmManager<br/>Tracks DataPoints"]
    end
    
    subgraph "Validation"
        StatsValidation["Statistics Validation<br/>ExpectedStatistics Dictionary"]
        DataPointsValidation["Data Points Validation<br/>DataPoints Count<br/>AlgorithmHistoryDataPoints"]
        StatusValidation["Algorithm Status<br/>Completed/RuntimeError"]
    end
    
    subgraph "Regression Algorithms"
        IRegressionDef["IRegressionAlgorithmDefinition<br/>QuantConnect.Interfaces"]
        CSharpAlgos["C# Algorithms<br/>Algorithm.CSharp/*.cs"]
        PythonAlgos["Python Algorithms<br/>Algorithm.Python/*.py"]
    end
    
    RegressionTests --> GetParams
    GetParams --> IRegressionDef
    IRegressionDef --> CSharpAlgos
    IRegressionDef --> PythonAlgos
    GetParams --> TestCaseGen
    
    TestCaseGen --> AlgoRunner
    AlgoRunner --> Config
    Config --> Handlers
    Handlers --> Engine
    Engine --> AlgoMgr
    
    AlgoMgr --> StatsValidation
    AlgoMgr --> DataPointsValidation
    AlgoMgr --> StatusValidation
    
    CSharpAlgos -.provides.-> StatsValidation
    PythonAlgos -.provides.-> StatsValidation
```

Sources: `[Tests/RegressionTests.cs:27-146]`, `[Tests/AlgorithmRunner.cs:45-309]`, `[Engine/Results/RegressionResultHandler.cs:39-174]`

## IRegressionAlgorithmDefinition Interface

Regression algorithms implement the `IRegressionAlgorithmDefinition` interface (`QuantConnect.Interfaces`), which defines expected test outcomes. The interface requires algorithms to specify:

| Property | Type | Purpose |
|----------|------|---------|
| `CanRunLocally` | `bool` | Whether the algorithm can run with open-source data |
| `Languages` | `List<Language>` | Languages the algorithm supports (C#, Python) |
| `DataPoints` | `long` | Expected count of data points consumed |
| `AlgorithmHistoryDataPoints` | `int` | Expected count of history request data points |
| `AlgorithmStatus` | `AlgorithmStatus` | Expected final status (Completed, RuntimeError) |
| `ExpectedStatistics` | `Dictionary<string, string>` | Expected performance metrics |

### Example Implementation

`[Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs:34-136]()` demonstrates a typical regression algorithm:

```csharp
public class BasicTemplateFrameworkAlgorithm : QCAlgorithm, IRegressionAlgorithmDefinition
{
    public bool CanRunLocally { get; } = true;
    public virtual List<Language> Languages { get; } = new() { Language.CSharp, Language.Python };
    public long DataPoints => 3943;
    public int AlgorithmHistoryDataPoints => 0;
    public AlgorithmStatus AlgorithmStatus => AlgorithmStatus.Completed;
    
    public Dictionary<string, string> ExpectedStatistics => new Dictionary<string, string>
    {
        {"Total Orders", "3"},
        {"Sharpe Ratio", "8.472"},
        {"Net Profit", "1.655%"},
        // ... more statistics
    };
}
```

Sources: `[Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs:34-136]`, `[Tests/RegressionTests.cs:88-117]`

## Test Discovery and Parameterization

The `RegressionTests` class (`[Tests/RegressionTests.cs:27-137]()`) discovers all regression algorithms through reflection and generates parameterized test cases.

### Test Discovery Flow

```mermaid
sequenceDiagram
    participant NUnit as "NUnit Framework"
    participant GetParams as "GetRegressionTestParameters<br/>Tests/RegressionTests.cs"
    participant Assembly as "Assembly Reflection"
    participant Instance as "IRegressionAlgorithmDefinition"
    participant TestCase as "TestCaseData"
    
    NUnit->>GetParams: Request test cases
    GetParams->>Assembly: Find types implementing<br/>IRegressionAlgorithmDefinition
    
    loop For each algorithm type
        Assembly->>Instance: Activator.CreateInstance(type)
        Instance->>GetParams: Check instance.CanRunLocally
        
        alt Can run locally
            loop For each language in instance.Languages
                GetParams->>TestCase: Create AlgorithmStatisticsTestParameters
                TestCase->>TestCase: SetName(language + "/" + algorithm)
            end
        end
    end
    
    GetParams->>NUnit: Return TestCaseData[]
    NUnit->>NUnit: Execute AlgorithmStatisticsRegression()
```

Sources: `[Tests/RegressionTests.cs:81-117]`

### Test Case Generation

The `GetRegressionTestParameters` method creates test cases dynamically:
- Uses reflection to find all types implementing `IRegressionAlgorithmDefinition` `[Tests/RegressionTests.cs:91-92]()`
- Filters for non-abstract types with default constructors `[Tests/RegressionTests.cs:93-94]()`
- Creates an instance to check `CanRunLocally` property `[Tests/RegressionTests.cs:96]()`
- Generates test cases for each supported language `[Tests/RegressionTests.cs:97]()`
- Orders by language and algorithm name `[Tests/RegressionTests.cs:100]()`

Sources: `[Tests/RegressionTests.cs:81-106]`

## AlgorithmRunner Execution System

The `AlgorithmRunner` class (`[Tests/AlgorithmRunner.cs:45-310]()`) orchestrates algorithm execution in an isolated test environment, configuring specialized handlers and capturing results for validation.

### AlgorithmRunner Components

```mermaid
graph TB
    subgraph "Input Configuration"
        Params["AlgorithmStatisticsTestParameters<br/>Algorithm name<br/>Expected statistics<br/>Language<br/>Expected status"]
        ConfigOverrides["Config.Set()<br/>QuantConnect.Configuration.Config"]
        CustomConfig["Optional Custom Config<br/>startDate, endDate<br/>initialCash<br/>setupHandler"]
    end
    
    subgraph "Environment Setup"
        Reset["Reset State<br/>Composer.Instance.Reset()<br/>SymbolCache.Clear()<br/>Config.Reset()"]
        LogConfig["Logging Configuration<br/>FileLogHandler<br/>CompositeLogHandler"]
        SystemHandlers["Initializer.GetSystemHandlers()<br/>JobQueue<br/>Messaging<br/>Api"]
        AlgoHandlers["Initializer.GetAlgorithmHandlers()<br/>RegressionSetupHandlerWrapper<br/>RegressionResultHandler<br/>RegressionHistoryProviderWrapper"]
    end
    
    subgraph "Execution"
        Engine["Lean.Engine.Engine"]
        AlgoMgr["AlgorithmManager.Run()<br/>Track DataPoints<br/>Track HistoryDataPoints"]
        Backtest["Backtest Execution"]
    end
    
    subgraph "Results Capture"
        Statistics["Final Statistics Dictionary"]
        DataPoints["algorithmManager.DataPoints"]
        HistoryDataPoints["algorithmManager.AlgorithmHistoryDataPoints"]
        Status["AlgorithmStatus"]
        Logs["Log Files<br/>./regression/Algorithm.log"]
    end
    
    Params --> ConfigOverrides
    ConfigOverrides --> Reset
    CustomConfig --> Reset
    Reset --> LogConfig
    LogConfig --> SystemHandlers
    SystemHandlers --> AlgoHandlers
    AlgoHandlers --> Engine
    Engine --> AlgoMgr
    AlgoMgr --> Backtest
    Backtest --> Statistics
    Backtest --> DataPoints
    Backtest --> HistoryDataPoints
    Backtest --> Status
    Backtest --> Logs
```

Sources: `[Tests/AlgorithmRunner.cs:47-224]`, `[Tests/RegressionTests.cs:34]`

### Configuration and Initialization

`[Tests/AlgorithmRunner.cs:87-117]()` sets up the execution environment:
- `algorithm-type-name`: Algorithm class name `[Tests/AlgorithmRunner.cs:87]()`
- `algorithm-language`: Language (CSharp or Python) `[Tests/AlgorithmRunner.cs:97]()`
- `algorithm-location`: Path to algorithm assembly or Python file `[Tests/AlgorithmRunner.cs:101-109]()`
- `setup-handler`: Defaults to `RegressionSetupHandlerWrapper` `[Tests/AlgorithmRunner.cs:92]()`
- `history-provider`: `RegressionHistoryProviderWrapper` `[Tests/AlgorithmRunner.cs:93]()`
- `result-handler`: `QuantConnect.Lean.Engine.Results.RegressionResultHandler` `[Tests/AlgorithmRunner.cs:95]()`
- `messaging-handler`: `QuantConnect.Tests.RegressionTestMessageHandler` `[Tests/AlgorithmRunner.cs:90]()`

Sources: `[Tests/AlgorithmRunner.cs:64-117]`, `[Tests/RegressionTests.cs:34]`

## Specialized Test Handlers

LEAN's regression testing uses specialized handlers that wrap standard components to add validation and tracking capabilities.

### RegressionResultHandler

The `RegressionResultHandler` (`[Engine/Results/RegressionResultHandler.cs:39-174]()`) extends `BacktestingResultHandler` to:
- Capture final statistics in `FinalStatistics` property `[Tests/AlgorithmRunner.cs:186]()`
- Log TPV and daily holdings values each day `[Engine/Results/RegressionResultHandler.cs:112-143]()`
- Log order events to a separate file for easier diffing `[Engine/Results/RegressionResultHandler.cs:150-174]()`
- Skip result analysis for performance (`RunResultsAnalysis = false`) `[Engine/Results/RegressionResultHandler.cs:79]()`

Sources: `[Engine/Results/RegressionResultHandler.cs:39-174]`, `[Tests/AlgorithmRunner.cs:184-191]`

## Statistics Validation

After algorithm execution completes, the test framework validates results against expected values.

### Validation Process

```mermaid
sequenceDiagram
    participant Runner as "AlgorithmRunner<br/>Tests/AlgorithmRunner.cs"
    participant AlgoMgr as "AlgorithmManager"
    participant Results as "RegressionResultHandler<br/>Engine/Results/RegressionResultHandler.cs"
    participant Validator as "AlgorithmStatisticsRegression<br/>Tests/RegressionTests.cs"
    participant NUnit as "NUnit Assertions"
    
    Runner->>AlgoMgr: Execute algorithm via Engine.Run()
    AlgoMgr->>Results: SamplePerformance/OrderEvent
    Results->>Results: Generate FinalStatistics
    
    Runner->>AlgoMgr: Get algorithmManager.DataPoints
    Runner->>AlgoMgr: Get algorithmManager.AlgorithmHistoryDataPoints
    Runner->>Results: Get results.FinalStatistics
    
    Runner->>Validator: AssertAlgorithmState
    
    Validator->>NUnit: Assert status matches
    
    loop For each expected statistic
        Validator->>NUnit: Assert key exists in actualStats
        Validator->>NUnit: Assert value matches (normalized)
    end
    
    Runner->>NUnit: Assert DataPoints match
    Runner->>NUnit: Assert HistoryDataPoints match
```

Sources: `[Tests/RegressionTests.cs:31-63]`, `[Tests/AlgorithmRunner.cs:274-307]`

### Validation Criteria

`[Tests/RegressionTests.cs:31-63]()` and `[Tests/AlgorithmRunner.cs:274-307]()` perform these checks:
1. **Algorithm Status Validation**: Compares terminal state against `ExpectedFinalStatus`.
2. **Statistics Validation**: Iterates through `ExpectedStatistics` dictionary, validating performance metrics.
3. **Data Points Validation**: Compares `algorithmManager.DataPoints` against expected counts.
4. **History Data Points Validation**: Compares `algorithmManager.AlgorithmHistoryDataPoints` against expected history request counts.

Sources: `[Tests/RegressionTests.cs:31-63]`, `[Tests/AlgorithmRunner.cs:274-307]`

## Log Management

The regression testing system maintains detailed logs for debugging and comparison (`[Tests/AlgorithmRunner.cs:76-139]()`):
- `./regression/`: Current test execution logs (`{Algorithm}.{language}.log`)
- `./regression/`: Order/TPV execution details (`{Algorithm}.{language}.details.log`)

Sources: `[Tests/AlgorithmRunner.cs:76-139]`, `[Engine/Results/RegressionResultHandler.cs:61-63]`

## Summary

The regression testing system provides comprehensive validation of LEAN's algorithmic trading engine through automated test discovery, multi-language execution, end-to-end backtesting via specialized handlers, and rigorous statistical verification.

Sources: `[Tests/RegressionTests.cs:27-137]`, `[Tests/AlgorithmRunner.cs:45-309]`, `[Engine/Results/RegressionResultHandler.cs:39-174]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm/QCAlgorithm.Universe.cs](Algorithm/QCAlgorithm.Universe.cs)
- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/Data/DynamicData.cs](Common/Data/DynamicData.cs)
- [Common/Data/Market/DataDictionary.cs](Common/Data/Market/DataDictionary.cs)
- [Common/Data/Slice.cs](Common/Data/Slice.cs)
- [Common/Data/UniverseSelection/FuncUniverse.cs](Common/Data/UniverseSelection/FuncUniverse.cs)
- [Common/Data/UniverseSelection/FuturesChainUniverse.cs](Common/Data/UniverseSelection/FuturesChainUniverse.cs)
- [Common/Data/UniverseSelection/OptionChainUniverse.cs](Common/Data/UniverseSelection/OptionChainUniverse.cs)
- [Common/Data/UniverseSelection/Universe.cs](Common/Data/UniverseSelection/Universe.cs)
- [Common/Data/UniverseSelection/UserDefinedUniverse.cs](Common/Data/UniverseSelection/UserDefinedUniverse.cs)
- [Common/Exceptions/AttributeErrorPythonExceptionInterpreter.cs](Common/Exceptions/AttributeErrorPythonExceptionInterpreter.cs)
- [Common/Exceptions/DllNotFoundPythonExceptionInterpreter.cs](Common/Exceptions/DllNotFoundPythonExceptionInterpreter.cs)
- [Common/Exceptions/IExceptionInterpreter.cs](Common/Exceptions/IExceptionInterpreter.cs)
- [Common/Exceptions/InvalidTokenPythonExceptionInterpreter.cs](Common/Exceptions/InvalidTokenPythonExceptionInterpreter.cs)
- [Common/Exceptions/KeyErrorPythonExceptionInterpreter.cs](Common/Exceptions/KeyErrorPythonExceptionInterpreter.cs)
- [Common/Exceptions/NoMethodMatchPythonExceptionInterpreter.cs](Common/Exceptions/NoMethodMatchPythonExceptionInterpreter.cs)
- [Common/Exceptions/ScheduledEventExceptionInterpreter.cs](Common/Exceptions/ScheduledEventExceptionInterpreter.cs)
- [Common/Exceptions/StackExceptionInterpreter.cs](Common/Exceptions/StackExceptionInterpreter.cs)
- [Common/Exceptions/UnsupportedOperandPythonExceptionInterpreter.cs](Common/Exceptions/UnsupportedOperandPythonExceptionInterpreter.cs)
- [Common/Exchange.cs](Common/Exchange.cs)
- [Common/ExtendedDictionary.cs](Common/ExtendedDictionary.cs)
- [Common/Global.cs](Common/Global.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Interfaces/IExtendedDictionary.cs](Common/Interfaces/IExtendedDictionary.cs)
- [Common/Messages/Messages.Exceptions.cs](Common/Messages/Messages.Exceptions.cs)
- [Common/Messages/Messages.QuantConnect.cs](Common/Messages/Messages.QuantConnect.cs)
- [Common/Messages/Messages.Securities.cs](Common/Messages/Messages.Securities.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Python/PythonData.cs](Common/Python/PythonData.cs)
- [Common/Util/CashAmountUtil.cs](Common/Util/CashAmountUtil.cs)
- [Engine/AlgorithmManager.cs](Engine/AlgorithmManager.cs)
- [Engine/DataFeeds/FileSystemDataFeed.cs](Engine/DataFeeds/FileSystemDataFeed.cs)
- [Engine/DataFeeds/IDataFeed.cs](Engine/DataFeeds/IDataFeed.cs)
- [Engine/DataFeeds/LiveTradingDataFeed.cs](Engine/DataFeeds/LiveTradingDataFeed.cs)
- [Engine/DataFeeds/SubscriptionDataReader.cs](Engine/DataFeeds/SubscriptionDataReader.cs)
- [Engine/DataFeeds/UniverseSelection.cs](Engine/DataFeeds/UniverseSelection.cs)
- [Engine/Engine.cs](Engine/Engine.cs)
- [Engine/HistoricalData/BrokerageHistoryProvider.cs](Engine/HistoricalData/BrokerageHistoryProvider.cs)
- [Engine/HistoricalData/SineHistoryProvider.cs](Engine/HistoricalData/SineHistoryProvider.cs)
- [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs](Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs)
- [Engine/HistoricalData/SynchronizingHistoryProvider.cs](Engine/HistoricalData/SynchronizingHistoryProvider.cs)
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
- [Tests/Common/Data/DynamicDataTests.cs](Tests/Common/Data/DynamicDataTests.cs)
- [Tests/Common/Data/SliceTests.cs](Tests/Common/Data/SliceTests.cs)
- [Tests/Common/Exceptions/AttributeErrorPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/AttributeErrorPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/FakeExceptionInterpreter.cs](Tests/Common/Exceptions/FakeExceptionInterpreter.cs)
- [Tests/Common/Exceptions/InvalidTokenPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/InvalidTokenPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/KeyErrorPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/KeyErrorPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/NoMethodMatchPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/NoMethodMatchPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/PythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/PythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/StackExceptionInterpreterTests.cs](Tests/Common/Exceptions/StackExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/UnsupportedOperandPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/UnsupportedOperandPythonExceptionInterpreterTests.cs)
- [Tests/Common/ExchangeTest.cs](Tests/Common/ExchangeTest.cs)
- [Tests/Common/ExtendedDictionaryTests.cs](Tests/Common/ExtendedDictionaryTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs](Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)
- [Tests/RegressionAlgorithms/Test_PythonExceptionInterpreter.py](Tests/RegressionAlgorithms/Test_PythonExceptionInterpreter.py)

</details>



This page provides definitions and technical context for codebase-specific terminology, jargon, abbreviations, and domain concepts used within the LEAN Algorithmic Trading Engine. It serves as a reference for onboarding engineers to understand how natural language trading concepts map to specific code entities.

## Purpose and Scope

The scope of this document covers critical core classes, data structures, execution components, infrastructure elements, and domain concepts. Every onboarding engineer should familiarize themselves with these terms to navigate the repository effectively.

---

## Core Engine Terminology

### QCAlgorithm
The primary user-facing base class for all trading algorithms. It exposes methods for subscribing to data, placing orders, managing indicators, scheduling events, and handling lifecycle hooks like `Initialize()` and `OnData()`.
*   **Definition**: `QCAlgorithm` base class [Algorithm/QCAlgorithm.cs:64-70]()
*   **Lifecycle Methods**: `Initialize()`, `OnData()`, `OnEndOfAlgorithm()`

### Algorithm Manager
The central execution loop that synchronizes data and invokes the algorithm's event handlers. It manages the state of the algorithm (e.g., `Running`, `Deleted`, `RuntimeError`) and ensures the algorithm does not exceed time limits per time-step.
*   **Implementation**: `AlgorithmManager.Run(...)` [Engine/AlgorithmManager.cs:120-121]()
*   **Key Function**: Processes time steps and invokes security updates, margin calls, and data updates [Engine/AlgorithmManager.cs:121-125]()

### Result Handler
A system component responsible for processing messages from the algorithm (logs, debugs, errors) and calculating performance statistics. It has different implementations for backtesting and live trading.
*   **Backtesting**: `BacktestingResultHandler` [Engine/Results/BacktestingResultHandler.cs:40]()
*   **Live**: `LiveTradingResultHandler` [Engine/Results/LiveTradingResultHandler.cs:45]()
*   **Interface**: `IResultHandler` [Engine/Results/IResultHandler.cs:1]()

### Setup Handler
Handles the initialization of the algorithm environment, including loading the algorithm assembly, setting up the brokerage connection, and establishing initial cash and holdings.
*   **Implementations**: `BrokerageSetupHandler` [Engine/Setup/BrokerageSetupHandler.cs:41](), `BacktestingSetupHandler` [Engine/Setup/BacktestingSetupHandler.cs:1]()

### Composer
LEAN's internal dependency injection and plugin composition engine. It scans loaded assemblies for component implementations (such as brokerages, data providers, factor file providers, and map file providers) using MEF (Managed Extensibility Framework) concepts.
*   **Code Pointer**: `Composer.Instance` used in setup handlers [Engine/Setup/BrokerageSetupHandler.cs:131]()

### Isolator
A security isolation and resource-limiting sandbox mechanism used to execute user algorithms safely, enforcing CPU, memory, and timeout constraints.
*   **Code Pointer**: Used via algorithm loaders [Engine/Setup/BrokerageSetupHandler.cs:107]()

---

## Data System Terminology

### Slice
A data container passed to the algorithm's `OnData` method. It contains all the data (`Tick`, `TradeBar`, `QuoteBar`, etc.) for a specific moment in time across all subscribed symbols.
*   **Code Pointer**: `Slice` class definition [Common/Data/Slice.cs:1]()

### TimeSlice
An internal engine-level structure representing a synchronized packet of data, universe changes, split events, dividend events, and transaction updates for a specific time step.
*   **Code Pointer**: Processed within `AlgorithmManager` [Engine/AlgorithmManager.cs:121-125]()

### BaseData
The foundational abstract base class for all data types in LEAN (e.g., `TradeBar`, `QuoteBar`, `Tick`, fundamental data, and custom data).
*   **Code Pointer**: `BaseData` class hierarchy

### Fill-Forward
A mechanism that repeats the last known data point when no new data arrives during a time step, ensuring continuous indicator calculations and backtest continuity.
*   **Code Pointer**: Configured via `SubscriptionDataConfig` [FileSystemDataFeed.cs:95-96]()

### Universe Selection
The process of dynamically adding or removing securities from the algorithm based on specific criteria (e.g., Coarse fundamental filters, Fine fundamental data, or custom criteria).
*   **Implementation**: `UniverseSelection` [Engine/DataFeeds/UniverseSelection.cs:34]()
*   **Code Pointer**: Managed via `QCAlgorithm.UniverseSettings` [Algorithm/QCAlgorithm.cs:49-50]()

### Symbol / SecurityIdentifier
`Symbol` represents a unique tradable asset identifier containing a unique `SecurityIdentifier` which encodes asset type, market, value, and alias details.
*   **Code Pointer**: `Symbol` class definitions

---

## Trading and Portfolio Terminology

### Buying Power / Margin
The monetary capacity available to open or maintain positions, governed by asset-class specific `IBuyingPowerModel` implementations (e.g., cash accounts vs. margin accounts).
*   **Code Pointer**: `IBuyingPowerModel` implementations in `QuantConnect.Securities`

### Object Store
A persistent key-value store available to algorithms for saving parameters, machine learning weights, or state across deployments (local disk or cloud storage).
*   **Code Pointer**: Initialized in `Engine.Run()` [Engine/Engine.cs:137]()

### QuantBook
A specialized research-oriented data access library mirroring `QCAlgorithm` functionality for use inside Jupyter notebooks and research environments.
*   **Code Pointer**: QuantBook API components

---

## Mapping Natural Language to Code Entities

The following diagrams bridge the gap between common trading terminology and the specific classes or files in the LEAN codebase.

### Diagram 1: Data Flow and Synchronization
This diagram shows how raw data is transformed into the `Slice` object used by the algorithm.

```mermaid
graph TD
    subgraph "Data Sources"
        A["DataQueueHandler (Live)"] -- "Raw Data" --> B["IDataFeed"]
        C["SubscriptionDataReader (Backtest)"] -- "Raw Data" --> B
    end

    subgraph "Synchronization Logic"
        B -- "SubscriptionDataConfig" --> D["SubscriptionSynchronizer"]
        D -- "Produces" --> E["TimeSlice"]
    end

    subgraph "Algorithm Execution"
        E -- "Passes to" --> F["AlgorithmManager.Run"]
        F -- "Invokes" --> G["QCAlgorithm.OnData(Slice)"]
    end

    style G stroke-width:4px
```
**Sources**: [Engine/AlgorithmManager.cs:121-125](), [Engine/DataFeeds/LiveTradingDataFeed.cs:117-135](), [Engine/DataFeeds/FileSystemDataFeed.cs:40-56]()

### Diagram 2: Execution and Result Pipeline
This diagram maps system orchestration from startup to results reporting.

```mermaid
graph LR
    subgraph "Engine Initialization"
        A["Engine.Run"] --> B["BrokerageSetupHandler"]
        B --> C["Composer (DI)"]
    end

    subgraph "Loop Execution"
        C --> D["AlgorithmManager.Run"]
        D --> E["BacktestingResultHandler / LiveTradingResultHandler"]
    end

    subgraph "Outputs"
        E --> F["MessagingHandler"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
```
**Sourcess**: [Engine/Engine.cs:87-147](), [Engine/Setup/BrokerageSetupHandler.cs:41-141](), [Engine/AlgorithmManager.cs:121-125]()

---

## Abbreviations and Jargon

| Term | Full Name / Definition | Code Reference |
| :--- | :--- | :--- |
| **BTH** | **Brokerage Transaction Handler**: Manages order routing and fills. | `BrokerageTransactionHandler` [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:1]() |
| **MHDB** | **Market Hours Database**: Source of truth for exchange schedules. | `MarketHoursDatabase` [Algorithm/QCAlgorithm.cs:138]() |
| **SPDB** | **Symbol Properties Database**: Metadata for trading symbols. | `SymbolPropertiesDatabase` [Algorithm/QCAlgorithm.cs:143]() |
| **Coarse** | **Coarse Universe Selection**: Initial filtering of thousands of symbols by price/volume. | `UniverseSelection` [Engine/DataFeeds/UniverseSelection.cs:34]() |
| **Fine** | **Fine Universe Selection**: Secondary filtering based on fundamental company data. | `UniverseSelection` [Engine/DataFeeds/UniverseSelection.cs:130-132]() |
| **FFed** | **Fill-Forward**: Repeating the previous bar if no update occurs. | `FileSystemDataFeed` [Engine/DataFeeds/FileSystemDataFeed.cs:95-96]() |

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:1](), [Algorithm/QCAlgorithm.cs:138-143](), [Engine/DataFeeds/UniverseSelection.cs:34](), [Engine/DataFeeds/FileSystemDataFeed.cs:95-96]()